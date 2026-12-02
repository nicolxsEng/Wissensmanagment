"""D37: Themen auf ALLEN klassischen Fragen 2015–2026 und KI als Thema (TF3).

Ergänzt AP11 (Stichprobe von 10.584 Titeln, bleibt unverändert dokumentiert). Alle Einstellungen
sind in docs/entscheidungen.md (D37) vor dem Lauf festgelegt.

uv run --group topics python scripts/20_topics_all.py all          # alles nacheinander
Einzelschritte (setzen nach Abbruch fort, fertige Schritte werden übersprungen):
  embed qwen|minilm              Vektoren aller Titel
  fit haupt|minilm|seed2|post    BERTopic (post = nur 2023–2026)
  zuordnung                      Gegenprobe D19: Ausreißer dem ähnlichsten Thema zugeordnet
  fastopic                       Gegenprobe Verfahren, gleiche Vektoren und Themenzahl
  sheets haupt|zuordnung|post    typische Titel und Prüftitel
  namen haupt|post               Qwen benennt (Prompt themen_namen v1)
  check haupt|zuordnung|post     Qwen + Phi-4 prüfen (Prompt themen_check v1)
  ki-themen                      Qwen + Phi-4: welche Themen sind KI-Themen (ki_thema v1)
  ki-suche                       Wortliste config/ai_mentions.txt auf alle Fragen
  ki-check                       Qwen + Phi-4 auf alle Treffer, Ministral auf 100 Konsensfälle
  eval                           Anteile, Gegenproben, Bericht results/topics_all/bericht.md

Probe (nur Technik, eigener Ordner, keine Projektdateien): SOV_D37_PROBE=20000 SOV_D37_DIR=/pfad
"""

import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime
from importlib.metadata import version
from pathlib import Path

import numpy as np
import polars as pl

from sov import config
from sov.ai_mentions import context, scan_rows
from sov.classify.data import model_input
from sov.coding import write_sheet
from sov.io import load_questions, load_texts
from sov.pruefung import compare, questions_confirmed
from sov.topics.core import N_KEYWORDS, vectorizer_kwargs

PROBE = int(os.environ.get("SOV_D37_PROBE", "0"))
if PROBE:  # Technikprobe: alles in einen eigenen Ordner, Projektdateien bleiben unberührt
    _base = Path(os.environ["SOV_D37_DIR"])
    OUT_P, INT, RES = _base / "processed", _base / "interim", _base / "results"
    TOPIC_DIR, KI_DIR = _base / "coding_topics", _base / "coding_ki"
    config.LLM_DIR = _base / "llm"
else:
    OUT_P = config.PROCESSED_DIR / "topics_all"
    INT = config.INTERIM_DIR / "topics_all"
    RES = config.RESULTS_DIR / "topics_all"
    TOPIC_DIR = config.CODING_DIR / "topics"
    KI_DIR = config.CODING_DIR / "ki"

YEARS = [y for y in config.YEARS if y >= config.TREND_START]  # 2015–2026
BASE, POST = config.BASE_YEAR, config.MAIN_POST_YEAR  # 2022 → 2024
MCS_SHARE = 0.0005  # min_cluster_size = 0,05 % der Titel (D37)
MIN_SAMPLES = 10  # wie AP11 (dort min_samples = min_cluster_size = 10)
MIN_SHARE_CHANGE = 0.005  # Gewinner/Verlierer nur unter Themen mit ≥ 0,5 % Anteil 2022 oder 2024
N_TYPICAL = 5
EMB = {
    "qwen": {"name": config.EMBEDDING_MODEL_D37, "prompt": config.EMBEDDING_PROMPT_D37,
             "batch": 64, "fp16": True},
    "minilm": {"name": config.EMBEDDING_MODEL, "prompt": None, "batch": 128, "fp16": False},
}  # fmt: skip
VARIANTS = {  # Vektoren, Seed, Jahre (None = alle)
    "haupt": ("qwen", config.SEED, None),
    "minilm": ("minilm", config.SEED, None),
    "seed2": ("qwen", config.SEED + 1, None),
    "post": ("qwen", config.SEED, (BASE + 1, max(YEARS))),
}
CODE_PREFIX = {"haupt": "A", "zuordnung": "A", "post": "P"}
KI_CATS = ("topic", "assistant", "mention", "none")
CHUNK = 50_000


def _script(name: str):
    spec = importlib.util.spec_from_file_location(name, config.PROJECT_ROOT / "scripts" / name)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def m16():
    """scripts/16_llm_coding.py mit den Themensätzen dieses Laufs."""
    if not hasattr(m16, "_m"):
        m = _script("16_llm_coding.py")
        m.TOPIC_DIR = TOPIC_DIR
        for v in ("haupt", "zuordnung", "post"):
            m.TOPIC_SETS[f"alle-{v}"] = (TOPIC_DIR / f"themen_benennen_alle-{v}.csv",
                                         OUT_P / f"checktitel_{v}.parquet")  # fmt: skip
        m16._m = m
    return m16._m


def log(msg: str) -> None:
    print(f"[{datetime.now():%d.%m. %H:%M:%S}] {msg}", flush=True)


# ----------------------------------------------------------------------------- Daten
def titles_all() -> pl.DataFrame:
    """Alle klassischen Fragen 2015–2026 (Oktober), nach question_id sortiert."""
    path = INT / "titel.parquet"
    if path.exists():
        return pl.read_parquet(path)
    q = load_questions(["question_id", "year", "is_classic", "title"], canonical_tags=False)
    q = q.filter(pl.col("is_classic") & pl.col("year").is_in(YEARS)).sort("question_id")
    if PROBE:
        q = q.sample(PROBE, seed=config.SEED).sort("question_id")
    q = q.select("question_id", "year", "title")
    INT.mkdir(parents=True, exist_ok=True)
    q.write_parquet(path)
    return q


def st_model(key: str):
    import torch  # noqa: PLC0415
    from sentence_transformers import SentenceTransformer  # noqa: PLC0415

    spec = EMB[key]
    kw = {"model_kwargs": {"torch_dtype": torch.float16}} if spec["fp16"] else {}
    device = "mps" if torch.backends.mps.is_available() else "cpu"
    return SentenceTransformer(spec["name"], device=device,
                               revision=config.MODEL_REVISIONS[spec["name"]], **kw)  # fmt: skip


def emb_path(key: str) -> Path:
    return INT / f"emb_{key}.npy"


def load_emb(key: str, mask: np.ndarray | None = None) -> np.ndarray:
    e = np.load(emb_path(key), mmap_mode="r")
    return np.asarray(e if mask is None else e[mask], dtype=np.float32)


def embed(key: str) -> None:
    if emb_path(key).exists():
        log(f"embed {key}: schon vorhanden")
        return
    t = titles_all()["title"].to_list()
    parts = INT / f"emb_{key}_teile"
    parts.mkdir(parents=True, exist_ok=True)
    model, spec = st_model(key), EMB[key]
    t0 = time.perf_counter()
    for i in range(0, len(t), CHUNK):
        p = parts / f"{i // CHUNK:03d}.npy"
        if p.exists():
            continue
        e = model.encode(t[i: i + CHUNK], batch_size=spec["batch"], prompt=spec["prompt"])
        np.save(p, e.astype(np.float16))
        log(f"embed {key}: {min(i + CHUNK, len(t))}/{len(t)} "
            f"({(time.perf_counter() - t0) / 60:.0f} min)")  # fmt: skip
    e = np.concatenate([np.load(parts / f"{i // CHUNK:03d}.npy") for i in range(0, len(t), CHUNK)])
    assert e.shape[0] == len(t)
    np.save(emb_path(key), e)
    shutil.rmtree(parts)
    log(f"embed {key}: fertig, {e.shape}")


# ----------------------------------------------------------------------------- Themen
def labels_path(v: str) -> Path:
    return OUT_P / f"labels_{v}.parquet"


def write_card(v: str, card: dict) -> None:
    RES.mkdir(parents=True, exist_ok=True)
    (RES / f"modell_{v}.json").write_text(json.dumps(card, indent=2, ensure_ascii=False))


def outlier_by_year(df: pl.DataFrame) -> dict:
    g = df.group_by("year").agg(ausreisser=(pl.col("topic_id") == -1).mean()).sort("year")
    return {str(y): round(s, 4) for y, s in zip(g["year"], g["ausreisser"], strict=True)}


def fit(v: str) -> None:
    """BERTopic wie AP11 (UMAP, HDBSCAN eom, c-TF-IDF, KeyBERTInspired), ohne Zusammenlegen und
    ohne Zuordnung der Ausreißer (D37)."""
    if labels_path(v).exists():
        log(f"fit {v}: schon vorhanden")
        return
    from bertopic import BERTopic  # noqa: PLC0415
    from bertopic.representation import KeyBERTInspired  # noqa: PLC0415
    from hdbscan import HDBSCAN  # noqa: PLC0415
    from sklearn.feature_extraction.text import CountVectorizer  # noqa: PLC0415
    from umap import UMAP  # noqa: PLC0415

    key, seed, yrs = VARIANTS[v]
    t = titles_all()
    mask = np.ones(t.height, bool) if yrs is None else t["year"].is_between(*yrs).to_numpy()
    sub = t.filter(pl.Series(mask))
    texts, e = sub["title"].to_list(), load_emb(key, mask)
    mcs = max(10, round(MCS_SHARE * len(texts)))
    log(f"fit {v}: {len(texts)} Titel, {key}, seed {seed}, min_cluster_size {mcs}")
    t0 = time.perf_counter()
    np.random.seed(seed)
    model = BERTopic(
        embedding_model=st_model(key),
        umap_model=UMAP(n_neighbors=15, n_components=5, min_dist=0.0, metric="cosine",
                        random_state=seed, low_memory=True, verbose=True),
        hdbscan_model=HDBSCAN(min_cluster_size=mcs, min_samples=MIN_SAMPLES, metric="euclidean",
                              cluster_selection_method="eom", core_dist_n_jobs=-1),
        vectorizer_model=CountVectorizer(**vectorizer_kwargs()),
        representation_model=KeyBERTInspired(),
        top_n_words=N_KEYWORDS, calculate_probabilities=False, low_memory=True, verbose=True,
    )  # fmt: skip
    topics, _ = model.fit_transform(texts, e)
    labels = np.asarray(topics, dtype=np.int64)
    ids = sorted(set(labels.tolist()) - {-1})
    kws = {int(k): [w for w, _ in model.get_topic(k)][:N_KEYWORDS] for k in ids}
    sizes = np.bincount(labels[labels >= 0], minlength=len(ids))
    df = sub.select("question_id", "year").with_columns(topic_id=pl.Series(labels))
    OUT_P.mkdir(parents=True, exist_ok=True)
    df.write_parquet(labels_path(v))
    (INT / f"themen_{v}.json").write_text(json.dumps(
        {str(k): {"size": int(sizes[k]), "keywords": kws[k]} for k in ids}, ensure_ascii=False))
    write_card(v, {
        "datum": datetime.now().isoformat(timespec="seconds"), "variante": v,
        "titel": len(texts), "jahre": list(yrs) if yrs else [YEARS[0], YEARS[-1]],
        "themen": len(ids), "ausreisser_roh": round(float(np.mean(labels == -1)), 4),
        "ausreisser_je_jahr": outlier_by_year(df), "seed": seed,
        "embedding_modell": EMB[key]["name"],
        "embedding_revision": config.MODEL_REVISIONS[EMB[key]["name"]],
        "embedding_prompt": EMB[key]["prompt"], "min_cluster_size": mcs,
        "min_samples": MIN_SAMPLES, "nr_topics": None,
        "umap": "n_neighbors=15, n_components=5, min_dist=0, cosine, low_memory",
        "hdbscan": "eom, euclidean", "darstellung": "c-TF-IDF + KeyBERTInspired",
        "labels_hash": hashlib.sha256(labels.tobytes()).hexdigest()[:12],
        "pakete": {p: version(p) for p in ("bertopic", "sentence-transformers", "umap-learn",
                                           "hdbscan", "scikit-learn", "torch")},
        "laufzeit_s": round(time.perf_counter() - t0, 1),
    })  # fmt: skip
    log(f"fit {v}: {len(ids)} Themen in {(time.perf_counter() - t0) / 60:.0f} min")


def centroids(e: np.ndarray, labels: np.ndarray, ids: list[int]) -> np.ndarray:
    """Mittelpunkt der normierten Vektoren je Thema (normiert)."""
    out = np.zeros((len(ids), e.shape[1]), dtype=np.float32)
    for i, k in enumerate(ids):
        x = e[labels == k]
        x = x / np.linalg.norm(x, axis=1, keepdims=True)
        c = x.mean(axis=0)
        out[i] = c / np.linalg.norm(c)
    return out


def zuordnung() -> None:
    """Gegenprobe D19: Ausreißer dem Thema mit dem ähnlichsten Mittelpunkt zuordnen."""
    if labels_path("zuordnung").exists():
        log("zuordnung: schon vorhanden")
        return
    df = pl.read_parquet(labels_path("haupt"))
    labels = df["topic_id"].to_numpy().copy()
    e = load_emb("qwen")
    ids = sorted(set(labels.tolist()) - {-1})
    c = centroids(e, labels, ids)
    out_idx = np.flatnonzero(labels == -1)
    for i in range(0, len(out_idx), CHUNK):
        j = out_idx[i: i + CHUNK]
        x = e[j] / np.linalg.norm(e[j], axis=1, keepdims=True)
        labels[j] = np.asarray(ids)[np.argmax(x @ c.T, axis=1)]
    df.with_columns(topic_id=pl.Series(labels)).write_parquet(labels_path("zuordnung"))
    log(f"zuordnung: {len(out_idx)} Ausreißer zugeordnet")


def fastopic() -> None:
    """Gegenprobe: FASTopic mit denselben Vektoren und derselben Themenzahl wie haupt."""
    if labels_path("fastopic").exists():
        log("fastopic: schon vorhanden")
        return
    import torch  # noqa: PLC0415
    from fastopic import FASTopic  # noqa: PLC0415
    from topmost.preprocess import Preprocess  # noqa: PLC0415

    class _Preset:  # Vektoren werden vorgegeben; nichts wird nachgeladen
        def encode(self, *a, **k):
            raise RuntimeError("FASTopic soll die vorgegebenen Vektoren nutzen")

    k = json.loads((RES / "modell_haupt.json").read_text())["themen"]
    t = titles_all()
    e = load_emb("qwen")
    np.random.seed(config.SEED)
    torch.manual_seed(config.SEED)
    t0 = time.perf_counter()
    model = FASTopic(k, preprocess=Preprocess(vocab_size=config.FASTOPIC_VOCAB),
                     doc_embed_model=_Preset(), device=config.FASTOPIC_DEVICE,
                     low_memory=True, low_memory_batch_size=config.FASTOPIC_BATCH,
                     num_top_words=N_KEYWORDS, verbose=True)  # fmt: skip
    _top, theta = model.fit_transform(t["title"].to_list(), epochs=config.FASTOPIC_EPOCHS,
                                      preset_doc_embeddings=e)  # fmt: skip
    theta = theta.detach().cpu().numpy() if hasattr(theta, "detach") else np.asarray(theta)
    labels = theta.argmax(axis=1).astype(np.int64)
    t.select("question_id", "year").with_columns(topic_id=pl.Series(labels)).write_parquet(
        labels_path("fastopic"))
    (INT / "themen_fastopic.json").write_text(json.dumps(
        {str(i): {"size": int((labels == i).sum()), "keywords": w.split()}
         for i, w in enumerate(model.get_top_words(N_KEYWORDS))}, ensure_ascii=False))
    write_card("fastopic", {
        "datum": datetime.now().isoformat(timespec="seconds"), "titel": t.height, "themen": k,
        "epochen": config.FASTOPIC_EPOCHS, "batch": config.FASTOPIC_BATCH,
        "vokabular": config.FASTOPIC_VOCAB, "geraet": config.FASTOPIC_DEVICE,
        "embedding_modell": EMB["qwen"]["name"], "seed": config.SEED,
        "pakete": {p: version(p) for p in ("fastopic", "topmost", "torch")},
        "laufzeit_s": round(time.perf_counter() - t0, 1),
    })  # fmt: skip
    log(f"fastopic: {k} Themen in {(time.perf_counter() - t0) / 60:.0f} min")


# ----------------------------------------------------------------------------- Benennen/Prüfen
def _norm(s: str) -> str:
    return " ".join(s.lower().split())


def sheets(v: str) -> None:
    """Je Thema 5 typische Titel (höchste Ähnlichkeit zum Mittelpunkt, ohne doppelte Titel) und
    10 davon getrennte zufällige Prüftitel aus den Fragen des Themas (D27, D37)."""
    sheet_path = TOPIC_DIR / f"themen_benennen_alle-{v}.csv"
    if (OUT_P / f"checktitel_{v}.parquet").exists():
        log(f"sheets {v}: schon vorhanden")
        return
    src = "haupt" if v == "zuordnung" else v
    key, _seed, yrs = VARIANTS[src]
    t = titles_all()
    mask = np.ones(t.height, bool) if yrs is None else t["year"].is_between(*yrs).to_numpy()
    df = pl.read_parquet(labels_path(v)).join(t.select("question_id", "title"), on="question_id",
                                              maintain_order="left")
    assert df["question_id"].to_list() == t.filter(pl.Series(mask))["question_id"].to_list()
    labels, titles = df["topic_id"].to_numpy(), df["title"].to_list()
    qids = df["question_id"].to_list()
    e = load_emb(key, mask)
    themen = json.loads((INT / f"themen_{src}.json").read_text())
    ids = sorted(int(k) for k in themen)
    if PROBE:
        ids = ids[:3]
    rng = np.random.default_rng(config.SEED + 41 + list(CODE_PREFIX).index(v))
    rows, checks, sheet = [], [], []
    c = centroids(e, labels, ids)
    for i, k in enumerate(ids):
        idx = np.flatnonzero(labels == k)
        x = e[idx] / np.linalg.norm(e[idx], axis=1, keepdims=True)
        order = idx[np.argsort(-(x @ c[i]), kind="stable")]
        typical, seen = [], set()
        for j in order:
            if _norm(titles[j]) not in seen:
                typical.append(j)
                seen.add(_norm(titles[j]))
            if len(typical) == N_TYPICAL:
                break
        rest = [j for j in rng.permutation(idx) if _norm(titles[j]) not in seen]
        check, seen_c = [], set()
        for j in rest:
            if _norm(titles[j]) not in seen_c:
                check.append(j)
                seen_c.add(_norm(titles[j]))
            if len(check) == config.TOPIC_CHECK_TITLES:
                break
        code = f"{CODE_PREFIX[v]}{i + 1:03d}"
        kws = ", ".join(themen[str(k)]["keywords"])
        rows.append({"code": code, "topic_id": k, "size": len(idx), "keywords": kws,
                     "typisch_ids": ",".join(str(qids[j]) for j in typical)})  # fmt: skip
        checks += [{"code": code, "titel": titles[j]} for j in check]
        typ = [titles[j] for j in typical] + [""] * (N_TYPICAL - len(typical))
        sheet.append({"code": code, "schluesselwoerter": kws,
                      **{f"typisch_{n + 1}": typ[n] for n in range(N_TYPICAL)}, "name": None})
    pl.DataFrame(rows).write_csv(OUT_P / f"mapping_{v}.csv")
    write_sheet(pl.DataFrame(sheet, schema_overrides={"name": pl.String}), sheet_path,
                entry_cols=("name",))  # fmt: skip
    pl.DataFrame(checks).write_parquet(OUT_P / f"checktitel_{v}.parquet")
    log(f"sheets {v}: {len(ids)} Themen")


def namen(v: str) -> None:
    m16().topic_names(f"alle-{v}")


def check(v: str) -> None:
    if v == "zuordnung":  # gleiche Themen und Namen wie haupt, nur andere Prüftitel
        shutil.copy(TOPIC_DIR / "llm_themen_namen_alle-haupt.csv",
                    TOPIC_DIR / "llm_themen_namen_alle-zuordnung.csv")  # fmt: skip
    m16().topic_check(f"alle-{v}")


def names_df(v: str) -> pl.DataFrame:
    src = "haupt" if v == "zuordnung" else v
    return pl.read_csv(TOPIC_DIR / f"llm_themen_namen_alle-{src}.csv", separator=";",
                       infer_schema=False).select("code", "name")  # fmt: skip


def ki_themen() -> None:
    """Beide Modelle stufen jedes benannte Thema als KI-Thema ein oder nicht (ki_thema v1)."""
    for v in ("haupt", "post"):
        mp = pl.read_csv(OUT_P / f"mapping_{v}.csv").join(names_df(v), on="code")
        items = [(r["code"], f"Topic name: {r['name']}\nKeywords: {r['keywords']}")
                 for r in mp.sort("code").to_dicts()]  # fmt: skip
        res = m16().run_both(f"ki-thema-alle-{v}", items, "ki_thema", ("yes", "no"))
        out = mp.select("code")
        for k, df in res.items():
            out = out.join(df.select(pl.col("id").alias("code"), pl.col("kategorie").alias(k)),
                           on="code", how="left")  # fmt: skip
        out = out.with_columns(ki=pl.all_horizontal(pl.col(k) == "yes" for k in res))
        out.write_csv(TOPIC_DIR / f"llm_ki_thema_alle-{v}.csv", separator=";", include_bom=True)
        log(f"ki-themen {v}: {int(out['ki'].sum())} von {out.height} Themen als KI eingestuft")


# ----------------------------------------------------------------------------- KI im Text
def _texts(ids: pl.Series, year: int | None = None) -> pl.DataFrame:
    """Titel, Fließtext und Code der angegebenen Fragen (optional nur ein Jahr)."""
    lf = load_texts(["question_id", "year", "title", "body_text", "body_code"])
    lf = lf.filter(pl.col("year") == year) if year else lf.filter(pl.col("year").is_in(YEARS))
    return (lf.join(ids.to_frame("question_id").lazy(), on="question_id", how="semi")
            .collect().sort("question_id"))  # fmt: skip


def ki_suche() -> None:
    path = OUT_P / "ki_treffer.parquet"
    if path.exists():
        log("ki-suche: schon vorhanden")
        return
    t0 = time.perf_counter()
    ids = titles_all()["question_id"]
    hits = []
    with ProcessPoolExecutor(max_workers=max(1, (os.cpu_count() or 2) - 2)) as ex:
        for y in YEARS:
            rows = list(_texts(ids, y).iter_rows())
            for part in ex.map(scan_rows, [rows[i: i + 5000] for i in range(0, len(rows), 5000)]):
                hits += part
    schema = {"question_id": pl.Int64, "year": pl.Int16, "terms": pl.List(pl.String),
              "im_titel": pl.Boolean}  # fmt: skip
    df = pl.DataFrame(hits, schema=schema).sort("question_id")
    OUT_P.mkdir(parents=True, exist_ok=True)
    df.write_parquet(path)
    log(f"ki-suche: {df.height} Fragen mit Treffer in {time.perf_counter() - t0:.0f} s")


def ki_items() -> list[tuple[str, str]]:
    hits = pl.read_parquet(OUT_P / "ki_treffer.parquet")
    tx = _texts(hits["question_id"]).join(hits.select("question_id", "terms"), on="question_id")
    items = []
    for r in tx.iter_rows(named=True):
        b, c = r["body_text"] or "", r["body_code"] or ""
        s = model_input(r["title"], b, c, max_chars=config.LLM_INPUT_MAX_CHARS)
        s += (f"\n\nMatched term(s): {', '.join(r['terms'])}\n"
              f"Context: ...{context(r['title'], b, c)}...")  # fmt: skip
        items.append((str(r["question_id"]), s))
    return items[:5] if PROBE else items


def ki_check() -> None:
    items = ki_items()
    res = m16().run_both("ki-erwaehnung", items, "ki_erwaehnung", KI_CATS)
    KI_DIR.mkdir(parents=True, exist_ok=True)
    for k, df in res.items():
        df.write_csv(KI_DIR / f"llm_ki_erwaehnung_{k}.csv", separator=";", include_bom=True)
    a, b = (res[k] for k in config.LLM_CODERS)
    cons = a.join(b, on="id", suffix="_b").filter(
        pl.col("kategorie").is_not_null() & (pl.col("kategorie") == pl.col("kategorie_b"))
    ).sort("id")
    n = min(config.PRUEF_FRAGEN_N, cons.height)
    sample = cons.sample(n, seed=config.SEED + 80, shuffle=True).sort("id")
    text = dict(items)
    k = config.LLM_CHECKER
    pr = m16().run_task("ki-erwaehnung-pruef", k, [(i, text[i]) for i in sample["id"]],
                        "ki_erwaehnung", KI_CATS)  # fmt: skip
    j = sample.select("id", "kategorie").join(pr.select("id", pl.col("kategorie").alias("p")),
                                              on="id").filter(pl.col("p").is_not_null())
    cmp = compare(j["p"].to_list(), j["kategorie"].to_list(), list(KI_CATS))
    out = {"stichprobe": n, "gueltig": j.height, "kappa": cmp["kappa"], "ci_low": cmp["ci_low"],
           "ci_high": cmp["ci_high"], "uebereinstimmung": cmp["uebereinstimmung"],
           "je_klasse": cmp["je_klasse"], "bestaetigt": bool(questions_confirmed(cmp)),
           "modell": config.LLM_MODELS[k]}  # fmt: skip
    RES.mkdir(parents=True, exist_ok=True)
    (RES / "ki_pruefung.json").write_text(json.dumps(out, indent=2, ensure_ascii=False))
    log(f"ki-check: {len(items)} Treffer, Prüfinstanz κ = {cmp['kappa']:.2f}")


# ----------------------------------------------------------------------------- Auswertung
def year_shares(df: pl.DataFrame) -> pl.DataFrame:
    """Anteil je Jahr und Thema (inkl. −1 = ohne klares Thema) an allen Fragen des Laufs."""
    n_year = df.group_by("year").len("n_year")
    return (df.group_by("year", "topic_id").len("n").join(n_year, on="year")
            .with_columns(share=pl.col("n") / pl.col("n_year")))  # fmt: skip


def change_table(df: pl.DataFrame, a: int = BASE, b: int = POST) -> pl.DataFrame:
    s = year_shares(df)
    wide = s.pivot(on="year", index="topic_id", values="share").with_columns(
        pl.exclude("topic_id").fill_null(0.0))
    pre = [str(y) for y in YEARS if y <= BASE and str(y) in wide.columns]
    post = [str(y) for y in YEARS if y > BASE and str(y) in wide.columns]
    return wide.with_columns(
        a=pl.col(str(a)), b=pl.col(str(b)), delta=pl.col(str(b)) - pl.col(str(a)),
        vorher=pl.mean_horizontal(pre), nachher=pl.mean_horizontal(post),
    ).with_columns(diff=pl.col("nachher") - pl.col("vorher"))  # fmt: skip


def check_summary(v: str) -> pl.DataFrame:
    from sov.topics.core import evaluate_checks  # noqa: PLC0415

    files = [TOPIC_DIR / f"llm_themen_check_alle-{v}_{k}.csv" for k in config.LLM_CODERS]
    a, b = (pl.read_csv(f, separator=";", infer_schema=False) for f in files)
    j = a.select("code", "nr", pl.col("passt").alias("passt_A")).join(
        b.select("code", "nr", pl.col("passt").alias("passt_B")), on=["code", "nr"])
    ev = evaluate_checks(j)
    return ev.with_columns(passung=(pl.col("passt_A") + pl.col("passt_B")) / (2 * pl.col("n")))


def match_other(main: pl.DataFrame, other: pl.DataFrame) -> dict:
    """Gegenprobe: je großem Haupt-Thema das Thema der Gegenprobe mit der größten Überschneidung;
    stimmen die Veränderungen 2022 → 2024 überein?"""
    from scipy.stats import spearmanr  # noqa: PLC0415
    from sklearn.metrics import adjusted_rand_score  # noqa: PLC0415

    j = main.select("question_id", "topic_id").join(
        other.select("question_id", pl.col("topic_id").alias("o")), on="question_id")
    both = j.filter((pl.col("topic_id") >= 0) & (pl.col("o") >= 0))
    best = (both.group_by("topic_id", "o").len().sort("len", descending=True)
            .group_by("topic_id").first().select("topic_id", "o"))  # fmt: skip
    cm, co = change_table(main), change_table(other).rename({"topic_id": "o"})
    big = cm.filter((pl.col("topic_id") >= 0) & ((pl.col("a") >= MIN_SHARE_CHANGE)
                                                 | (pl.col("b") >= MIN_SHARE_CHANGE)))
    t = big.select("topic_id", "delta").join(best, on="topic_id").join(
        co.select("o", pl.col("delta").alias("delta_o")), on="o")
    rho = spearmanr(t["delta"], t["delta_o"]).statistic if t.height > 2 else float("nan")
    same = float(((t["delta"] > 0) == (t["delta_o"] > 0)).mean()) if t.height else float("nan")
    return {"themen_verglichen": t.height, "spearman_delta": round(float(rho), 3),
            "gleiche_richtung": round(same, 3),
            "ari_beide_mit_thema": round(float(
                adjusted_rand_score(both["topic_id"], both["o"])), 3),
            "ari_alle": round(float(adjusted_rand_score(j["topic_id"], j["o"])), 3)}  # fmt: skip


def _pct(x: float | None, d: int = 1) -> str:
    return "–" if x is None else f"{100 * x:.{d}f}".replace(".", ",") + " %"


def _pp(x: float) -> str:
    return f"{100 * x:+.1f}".replace(".", ",")


def evaluate() -> None:
    RES.mkdir(parents=True, exist_ok=True)
    t = titles_all()
    summ: dict = {"datum": datetime.now().isoformat(timespec="seconds"), "fragen": t.height}
    n_year = t.group_by("year").len("n_year").sort("year")

    # --- Hauptmessung: Themen auf allen Titeln
    main = pl.read_parquet(labels_path("haupt"))
    mp = pl.read_csv(OUT_P / "mapping_haupt.csv").join(names_df("haupt"), on="code")
    ki_t = pl.read_csv(TOPIC_DIR / "llm_ki_thema_alle-haupt.csv", separator=";")
    ev = check_summary("haupt")
    ch = change_table(main)
    tab = (mp.join(ev, on="code", how="left").join(ki_t.select("code", "ki"), on="code", how="left")
           .join(ch, on="topic_id", how="left")
           .with_columns(bestanden=pl.col("bestanden").fill_null(False) &
                         (pl.col("name").str.to_lowercase() != "unclear"))
           .sort("delta", descending=True))  # fmt: skip
    tab.drop("typisch_ids").write_csv(RES / "themen_haupt.csv")
    n_top, n_ok = tab.height, int(tab["bestanden"].sum())
    cov = ch.filter(pl.col("topic_id") == -1).select(
        [(1 - pl.col(str(y))).alias(str(y)) for y in YEARS]).row(0)
    summ["haupt"] = {
        "themen": n_top, "bestanden": n_ok, "anteil_bestanden": round(n_ok / n_top, 4),
        "kriterium_erfuellt": n_ok / n_top >= 0.8,
        "mittlere_passung": round(float(tab["passung"].mean()), 4),
        "unclear": tab.filter(pl.col("name").str.to_lowercase() == "unclear").height,
        "abdeckung_je_jahr": {str(y): round(c, 4) for y, c in zip(YEARS, cov, strict=True)},
        "ki_themen": int(tab["ki"].fill_null(False).sum()),
    }  # fmt: skip
    ev_z = check_summary("zuordnung")
    summ["zuordnung"] = {"bestanden": int(ev_z["bestanden"].sum()), "themen": ev_z.height,
                         "anteil_bestanden": round(float(ev_z["bestanden"].mean()), 4),
                         "mittlere_passung": round(float(ev_z["passung"].mean()), 4)}  # fmt: skip

    # --- Gegenproben und Stabilität
    from sklearn.metrics import adjusted_rand_score  # noqa: PLC0415

    for v in ("minilm", "fastopic"):
        if labels_path(v).exists():
            summ[f"gegenprobe_{v}"] = match_other(main, pl.read_parquet(labels_path(v)))
    if labels_path("seed2").exists():
        s2 = main.join(pl.read_parquet(labels_path("seed2")).select(
            "question_id", pl.col("topic_id").alias("s")), on="question_id")
        summ["stabilitaet_seed2"] = {
            "ari_alle": round(float(adjusted_rand_score(s2["topic_id"], s2["s"])), 3),
            "themen_seed2": json.loads((RES / "modell_seed2.json").read_text())["themen"]}

    # --- Modell nur 2023–2026
    post = pl.read_parquet(labels_path("post"))
    mp_p = pl.read_csv(OUT_P / "mapping_post.csv").join(names_df("post"), on="code")
    ev_p = check_summary("post")
    ki_p = pl.read_csv(TOPIC_DIR / "llm_ki_thema_alle-post.csv", separator=";")
    e = load_emb("qwen")
    ids_h = mp["topic_id"].to_list()
    c_h = centroids(e, main["topic_id"].to_numpy(), ids_h)
    mask = t["year"].is_between(BASE + 1, max(YEARS)).to_numpy()
    ids_p = mp_p["topic_id"].to_list()
    c_p = centroids(e[mask], post["topic_id"].to_numpy(), ids_p)
    sim = c_p @ c_h.T
    near = pl.DataFrame({"topic_id": ids_p, "naechstes_haupt": [mp["code"][int(i)] for i in
                                                                 sim.argmax(1)],
                         "aehnlichkeit": sim.max(1).round(3)})  # fmt: skip
    tab_p = (mp_p.join(ev_p, on="code", how="left").join(ki_p.select("code", "ki"), on="code",
                                                          how="left")
             .join(near, on="topic_id")
             .join(mp.select(pl.col("code").alias("naechstes_haupt"),
                             pl.col("name").alias("name_haupt")), on="naechstes_haupt")
             .with_columns(bestanden=pl.col("bestanden").fill_null(False) &
                           (pl.col("name").str.to_lowercase() != "unclear"))
             .sort("size", descending=True))  # fmt: skip
    tab_p.drop("typisch_ids").write_csv(RES / "themen_post.csv")
    summ["post"] = {"themen": tab_p.height, "bestanden": int(tab_p["bestanden"].sum()),
                    "anteil_bestanden": round(float(tab_p["bestanden"].mean()), 4),
                    "ausreisser": round(float((post["topic_id"] == -1).mean()), 4),
                    "ki_themen": int(tab_p["ki"].fill_null(False).sum())}  # fmt: skip

    # --- KI als Thema: drei Messungen je Jahr
    q = load_questions(["question_id", "year", "is_classic", "tags", "n_ai_tags"]).filter(
        pl.col("is_classic") & pl.col("year").is_in(YEARS)).join(
        t.select("question_id"), on="question_id")  # fmt: skip
    hits = pl.read_parquet(OUT_P / "ki_treffer.parquet")
    cod = {k: pl.read_csv(KI_DIR / f"llm_ki_erwaehnung_{k}.csv", separator=";",
                          schema_overrides={"id": pl.Int64}) for k in config.LLM_CODERS}
    a, b = (cod[k] for k in config.LLM_CODERS)
    kc = a.select(pl.col("id").alias("question_id"), pl.col("kategorie").alias("ka")).join(
        b.select(pl.col("id").alias("question_id"), pl.col("kategorie").alias("kb")),
        on="question_id").with_columns(
        konsens=pl.when(pl.col("ka") == pl.col("kb")).then("ka").otherwise(pl.lit("uneinig")))
    ki_codes = tab.filter(pl.col("ki").fill_null(False))["topic_id"].to_list()
    qq = (q.join(hits.select("question_id", treffer=pl.lit(True)), on="question_id", how="left")
          .join(kc.select("question_id", "konsens"), on="question_id", how="left")
          .join(main.select("question_id", "topic_id"), on="question_id")
          .with_columns(treffer=pl.col("treffer").fill_null(False)))  # fmt: skip
    ki_year = qq.group_by("year").agg(
        n=pl.len(), tags=(pl.col("n_ai_tags") > 0).mean(), treffer=pl.col("treffer").mean(),
        thema=(pl.col("konsens") == "topic").mean(),
        hilfe=(pl.col("konsens") == "assistant").mean(),
        erwaehnt=(pl.col("konsens") == "mention").mean(),
        keine_ki=(pl.col("konsens") == "none").mean(),
        uneinig=(pl.col("konsens") == "uneinig").mean(),
        ki_themen=pl.col("topic_id").is_in(ki_codes).mean(),
    ).sort("year").with_columns(thema_oder_hilfe=pl.col("thema") + pl.col("hilfe"))  # fmt: skip
    ki_year.write_csv(OUT_P / "ki_anteile.csv")
    summ["ki_je_jahr"] = ki_year.to_dicts()
    if (RES / "ki_pruefung.json").exists():
        summ["ki_pruefung"] = json.loads((RES / "ki_pruefung.json").read_text())
    year_shares(main).sort("year", "topic_id").write_csv(OUT_P / "themen_anteile.csv")
    (RES / "zusammenfassung.json").write_text(json.dumps(summ, indent=2, ensure_ascii=False))
    write_report(summ, tab, tab_p, ki_year, n_year)
    log("eval: fertig → results/topics_all/bericht.md")


def write_report(summ, tab, tab_p, ki_year, n_year) -> None:
    h, z = summ["haupt"], summ["zuordnung"]
    ok = "erfüllt" if h["kriterium_erfuellt"] else "**nicht erfüllt** – Themen nur als Hinweis"
    L = [
        "# Themen auf allen Fragen und KI als Thema (D37)", "",
        f"Erzeugt: {datetime.now():%d.%m.%Y %H:%M}. "
        f"{summ['fragen']:,}".replace(",", ".") + " klassische Fragen "
        f"(Oktober 2015–2026), keine Stichprobe. Vektoren: {EMB['qwen']['name']}; "
        f"Themen: BERTopic ohne Zusammenlegen; Namen: {config.LLM_MODELS['qwen']}; "
        f"geprüft von {' und '.join(config.LLM_MODELS[k] for k in config.LLM_CODERS)} "
        "(Modellurteile, keine menschliche Prüfung, D30).", "",
        "## Prüfung der Themen", "",
        "| Lauf | Themen | bestanden | Anteil | mittlere Passung |", "|---|---|---|---|---|",
        f"| Haupt (Ausreißer = ohne klares Thema) | {h['themen']} | {h['bestanden']} | "
        f"{_pct(h['anteil_bestanden'], 0)} | {_pct(h['mittlere_passung'], 0)} |",
        f"| Gegenprobe Zuordnung (D19) | {z['themen']} | {z['bestanden']} | "
        f"{_pct(z['anteil_bestanden'], 0)} | {_pct(z['mittlere_passung'], 0)} |",
        f"| Nur 2023–2026 | {summ['post']['themen']} | {summ['post']['bestanden']} | "
        f"{_pct(summ['post']['anteil_bestanden'], 0)} | – |", "",
        f"Kriterium ≥ 80 % bestandene Themen (Hauptlauf): {ok}. „unclear“: {h['unclear']}.", "",
        "Abdeckung (Anteil der Fragen mit Thema) je Jahr: "
        + ", ".join(f"{y}: {_pct(c, 0)}" for y, c in h["abdeckung_je_jahr"].items()) + ".", "",
        "## Gegenproben", "",
    ]  # fmt: skip
    for k, lab in (("gegenprobe_minilm", "BERTopic mit all-MiniLM-L6-v2"),
                   ("gegenprobe_fastopic", "FASTopic, gleiche Vektoren und Themenzahl")):
        if k in summ:
            g = summ[k]
            L.append(f"- {lab}: {g['themen_verglichen']} große Themen verglichen, Spearman der "
                     f"Veränderung 2022 → 2024 = {g['spearman_delta']}, gleiche Richtung "
                     f"{_pct(g['gleiche_richtung'], 0)}, ARI {g['ari_beide_mit_thema']}.")
    if "stabilitaet_seed2" in summ:
        s = summ["stabilitaet_seed2"]
        L.append(f"- Zweiter Seed: ARI {s['ari_alle']} ({s['themen_seed2']} Themen).")
    big = tab.filter((pl.col("a") >= MIN_SHARE_CHANGE) | (pl.col("b") >= MIN_SHARE_CHANGE))
    L += ["", "## Größte Veränderungen 2022 → 2024 (Themen mit ≥ 0,5 % Anteil, Anteile an allen "
          "Fragen)", "", "| Code | Name | Schlüsselwörter | 2022 | 2024 | Δ (Pp.) | passt | "
          "bestanden | KI |", "|---|---|---|---|---|---|---|---|---|"]  # fmt: skip
    for r in pl.concat([big.head(10), big.tail(10)]).unique("code", keep="first",
                                                            maintain_order=True).to_dicts():
        nm = r["name"] if r["bestanden"] else f"{r['name']} (nicht bestätigt)"
        L.append(f"| {r['code']} | {nm} | {', '.join(r['keywords'].split(', ')[:4])} | "
                 f"{_pct(r['a'])} | {_pct(r['b'])} | {_pp(r['delta'])} | {r['passt_A']}/"
                 f"{r['passt_B']} | {'ja' if r['bestanden'] else 'nein'} | "
                 f"{'ja' if r['ki'] else ''} |")  # fmt: skip
    L += ["", "## Größte Themen des Modells 2023–2026", "",
          "| Code | Name | Fragen | ähnlichstes Hauptthema | Ähnlichkeit | bestanden | KI |",
          "|---|---|---|---|---|---|---|"]  # fmt: skip
    for r in tab_p.head(15).to_dicts():
        L.append(f"| {r['code']} | {r['name']} | {r['size']} | {r['name_haupt']} | "
                 f"{r['aehnlichkeit']:.2f} | {'ja' if r['bestanden'] else 'nein'} | "
                 f"{'ja' if r['ki'] else ''} |")  # fmt: skip
    L += ["", "## KI als Thema je Jahr (Anteile an allen Fragen)", "",
          "| Jahr | Fragen | KI-Tags | Wortliste | KI ist Thema | KI als Hilfe | nur erwähnt | "
          "keine KI | uneinig | KI-Themen |", "|---|---|---|---|---|---|---|---|---|---|"]
    for r in ki_year.to_dicts():
        L.append(f"| {r['year']} | {r['n']} | {_pct(r['tags'], 2)} | {_pct(r['treffer'], 2)} | "
                 f"{_pct(r['thema'], 2)} | {_pct(r['hilfe'], 2)} | {_pct(r['erwaehnt'], 2)} | "
                 f"{_pct(r['keine_ki'], 2)} | {_pct(r['uneinig'], 2)} | "
                 f"{_pct(r['ki_themen'], 2)} |")  # fmt: skip
    if "ki_pruefung" in summ:
        p = summ["ki_pruefung"]
        L += ["", f"Prüfinstanz {p['modell']} auf {p['gueltig']} zufälligen Konsensfällen: "
              f"κ = {p['kappa']:.2f} [{p['ci_low']:.2f}; {p['ci_high']:.2f}], "
              f"→ {'bestätigt' if p['bestaetigt'] else 'nicht bestätigt'} (Kriterium κ ≥ 0,61)."]
    (RES / "bericht.md").write_text("\n".join(L) + "\n", encoding="utf-8")


# ----------------------------------------------------------------------------- Ablauf
ALL = [("ki-suche",), ("embed", "qwen"), ("embed", "minilm"), ("fit", "haupt"),
       ("zuordnung",), ("sheets", "haupt"), ("sheets", "zuordnung"), ("namen", "haupt"),
       ("check", "haupt"), ("check", "zuordnung"), ("fit", "post"), ("sheets", "post"),
       ("namen", "post"), ("check", "post"), ("ki-themen",), ("fit", "minilm"),
       ("fit", "seed2"), ("fastopic",), ("ki-check",), ("eval",)]  # fmt: skip
STEPS = {"embed": embed, "fit": fit, "zuordnung": zuordnung, "fastopic": fastopic,
         "sheets": sheets, "namen": namen, "check": check, "ki-themen": ki_themen,
         "ki-suche": ki_suche, "ki-check": ki_check, "eval": evaluate}  # fmt: skip


def run_all() -> None:
    """Jeder Schritt in einem eigenen Prozess (gibt den Speicher danach frei)."""
    for step in ALL:
        log(f"=== {' '.join(step)}")
        subprocess.run([sys.executable, __file__, *step], check=True)


if __name__ == "__main__":
    args = sys.argv[1:] or ["all"]
    if args[0] == "all":
        run_all()
    else:
        STEPS[args[0]](*args[1:])
