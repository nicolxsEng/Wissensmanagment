"""AP26 (D43 Teil B): Themen aller klassischen Fragen 2015–2026 aus Titel + Text, KI als Thema.

Einstellungen = Sieger des Modellvergleichs AP25 (`SIEGER`, results/tf3_vergleich/auswahl.json)
und D43 Teil B, vor dem Lauf festgelegt. D37 (scripts/20_topics_all.py) bleibt unverändert.
Der Vergleich hat Vektormodelle (MiniLM, gte) und Verfahren (FASTopic) schon an denselben Fragen
gegenübergestellt; hier laufen nur Hauptmodell, Modell 2023–2026, zweiter Seed und Zuordnung.

uv run --group topics python scripts/27_tf3_haupt.py stufe1 stufe2   # Block A ≈ 3,5 h
uv run --group topics python scripts/27_tf3_haupt.py stufe3          # Block B ≈ 5 h
Stufe 2 endet mit dem Zwischenhalt (D43 Teil B): Stufe 3 nur, wenn das Kriterium erfüllt ist.
Einzelschritte (fortsetzbar, fertige Teile werden übersprungen):
  daten | embed | fit haupt|post|seed2 | zuordnung | sheets haupt|post|zuordnung
  | namen haupt|post | fragen | zwischenhalt | check haupt|post|zuordnung | ki-themen
  | ki-check | eval
Technikprobe (eigener Ordner, keine Projektdateien): SOV_TF3H_PROBE=20000 SOV_TF3H_DIR=<pfad>
"""

import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import time
from datetime import datetime
from importlib.metadata import version
from pathlib import Path

import numpy as np
import polars as pl

from sov import config
from sov.device import torch_device
from sov.io import load_questions, load_texts
from sov.llm import model_digests, name_one, run_task
from sov.pruefung import compare, questions_confirmed
from sov.topics.core import N_KEYWORDS, vectorizer_kwargs
from sov.topics.evaluate import correct_share, topic_pass, unique_name_share
from sov.topics.text_input import body_excerpt, question_text

PROBE = int(os.environ.get("SOV_TF3H_PROBE", "0"))
if PROBE:
    _base = Path(os.environ["SOV_TF3H_DIR"])
    INT, OUT, RES = _base / "interim", _base / "processed", _base / "results"
    TOPIC_DIR, KI_DIR = _base / "coding_topics", _base / "coding_ki"
    config.LLM_DIR = _base / "llm"
else:
    INT = config.INTERIM_DIR / "topics_d43"
    OUT = config.PROCESSED_DIR / "topics_d43"
    RES = config.RESULTS_DIR / "topics_d43"
    TOPIC_DIR = config.CODING_DIR / "topics_d43"
    KI_DIR = config.CODING_DIR / "ki_d43"

# ----------------------------------------------------------------------------- D43 Teil B
SIEGER = "K8"  # Sieger AP25 (results/tf3_vergleich/auswahl.json, 04.12.2026), D43 Teil B
SETTINGS = {  # Kandidat aus AP25 -> (Modell, Anweisung, fp16, Stapel, Ausreißer zuordnen?)
    "K4": (config.EMBEDDING_MODEL_D37, config.EMBEDDING_PROMPT_D43, True, 32, False),
    "K5": (config.EMBEDDING_MODEL_GTE, None, True, 128, False),
    "K8": (config.EMBEDDING_MODEL_D37, config.EMBEDDING_PROMPT_D43, True, 32, True),
}
EMB_NAME, EMB_PROMPT, EMB_FP16, EMB_BATCH, ZUORDNUNG_HAUPT = SETTINGS[SIEGER]
YEARS = [y for y in config.YEARS if y >= config.TREND_START]  # 2015–2026
BASE, POST = config.BASE_YEAR, config.MAIN_POST_YEAR
MCS_SHARE, MIN_SAMPLES = 0.0005, 10  # wie D37
MIN_SHARE_CHANGE = 0.005  # Gewinner/Verlierer nur unter Themen mit ≥ 0,5 % 2022 oder 2024
N_TYPICAL = 5
SEED = config.SEED + 400  # Ziehungen + 0…; Prüffragen + 10; Wahltest + 20; KI-Prüfung + 30
N_FRAGEN = (500, 500)  # Prüffragen 2015–2022 und 2023–2026 (gewichtet zurückgerechnet)
VARIANTS = {"haupt": (config.SEED, None), "seed2": (config.SEED + 1, None),
            "post": (config.SEED, (BASE + 1, max(YEARS)))}  # fmt: skip
CODE_PREFIX = {"haupt": "H", "zuordnung": "H", "post": "P"}
CHECKERS = list(config.LLM_CODERS)  # qwen, phi
NAMER, CHOICE_MODEL = "qwen", "phi"
UNCLEAR = "unclear"
KI_THEMA_CATS = ("genai", "ml", "none")
KI_CATS = ("topic", "assistant", "mention", "none")
CHUNK = 50_000


def log(msg: str) -> None:
    print(f"[{datetime.now():%d.%m. %H:%M:%S}] {msg}", flush=True)


def _script(name: str):
    spec = importlib.util.spec_from_file_location(name, config.PROJECT_ROOT / "scripts" / name)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def m20():
    """D37-Skript nur lesend: Anteile, Veränderungen, KI-Treffer der Wortliste (ki_treffer)."""
    if not hasattr(m20, "_m"):
        m20._m = _script("20_topics_all.py")
    return m20._m


# ----------------------------------------------------------------------------- Daten
def questions() -> pl.DataFrame:
    """Alle klassischen Fragen 2015–2026: Titel, Fließtext (500 Zeichen, ohne Code), Kennzeichen
    `vergleich` (in der AP25-Stichprobe) und `pruef` (Prüffrage dieses Laufs)."""
    path = INT / "fragen.parquet"
    if path.exists():
        return pl.read_parquet(path)
    q = load_questions(["question_id", "year", "is_classic", "title"], canonical_tags=False)
    q = q.filter(pl.col("is_classic") & pl.col("year").is_in(YEARS)).sort("question_id")
    if PROBE:
        q = q.sample(PROBE, seed=config.SEED).sort("question_id")
    q = q.select("question_id", "year", "title")
    ids = q.select("question_id").lazy()
    body = load_texts(["question_id", "body_text"]).join(ids, on="question_id", how="semi")
    body = body.collect()
    q = q.join(body, on="question_id", how="left", maintain_order="left")
    q = q.with_columns(body=pl.Series([body_excerpt(b, config.D43_BODY_CHARS)
                                       for b in q["body_text"]])).drop("body_text")  # fmt: skip
    vgl = config.INTERIM_DIR / "tf3_vergleich" / "stichprobe.parquet"
    ids_v = pl.read_parquet(vgl, columns=["question_id"]) if vgl.exists() and not PROBE else None
    q = q.with_columns(vergleich=pl.col("question_id").is_in(
        [] if ids_v is None else ids_v["question_id"].to_list()))  # fmt: skip
    pool = q.filter(~pl.col("vergleich"))
    n_pre, n_post = (20, 20) if PROBE else N_FRAGEN
    pre = pool.filter(pl.col("year") <= BASE).sample(n_pre, seed=SEED + 10)
    post = pool.filter(pl.col("year") > BASE).sample(n_post, seed=SEED + 11)
    ids = pl.concat([pre, post])["question_id"].to_list()
    q = q.with_columns(pruef=pl.col("question_id").is_in(ids))
    INT.mkdir(parents=True, exist_ok=True)
    q.write_parquet(path)
    log(f"daten: {q.height} Fragen, davon {int(q['vergleich'].sum())} aus AP25 und "
        f"{len(ids)} Prüffragen")  # fmt: skip
    return q


def texts() -> list[str]:
    q = questions()
    return [question_text(t, b, config.D43_BODY_CHARS)
            for t, b in zip(q["title"], q["body"], strict=True)]  # fmt: skip


# ----------------------------------------------------------------------------- Vektoren
def st_model():
    import torch  # noqa: PLC0415
    from sentence_transformers import SentenceTransformer  # noqa: PLC0415

    kw = {"model_kwargs": {"torch_dtype": torch.float16}} if EMB_FP16 else {}
    m = SentenceTransformer(EMB_NAME, device=torch_device(),
                            revision=config.MODEL_REVISIONS[EMB_NAME], **kw)  # fmt: skip
    m.max_seq_length = config.D43_MAX_SEQ
    return m


def emb_path() -> Path:
    return INT / "emb.npy"


def load_emb(mask: np.ndarray | None = None) -> np.ndarray:
    e = np.load(emb_path(), mmap_mode="r")
    return np.asarray(e if mask is None else e[mask], dtype=np.float32)


def embed() -> None:
    if emb_path().exists():
        log("embed: schon vorhanden")
        return
    t = texts()
    parts = INT / "emb_teile"
    parts.mkdir(parents=True, exist_ok=True)
    model = st_model()
    t0 = time.perf_counter()
    for i in range(0, len(t), CHUNK):
        p = parts / f"{i // CHUNK:03d}.npy"
        if p.exists():
            continue
        e = model.encode(t[i : i + CHUNK], batch_size=EMB_BATCH, prompt=EMB_PROMPT)
        np.save(p, e.astype(np.float16))
        log(f"embed: {min(i + CHUNK, len(t))}/{len(t)} ({(time.perf_counter() - t0) / 60:.0f} min)")
    e = np.concatenate([np.load(parts / f"{i // CHUNK:03d}.npy") for i in range(0, len(t), CHUNK)])
    assert e.shape[0] == len(t)
    np.save(emb_path(), e)
    shutil.rmtree(parts)
    card("embed", {"modell": EMB_NAME, "revision": config.MODEL_REVISIONS[EMB_NAME],
                   "anweisung": EMB_PROMPT, "max_seq_length": config.D43_MAX_SEQ,
                   "fliesstext_zeichen": config.D43_BODY_CHARS, "fragen": len(t),
                   "geraet": torch_device(), "laufzeit_s": round(time.perf_counter() - t0, 1),
                   "pakete": {p: version(p) for p in ("sentence-transformers", "transformers",
                                                      "torch")}})  # fmt: skip
    log(f"embed: fertig, {e.shape}")


# ----------------------------------------------------------------------------- Themen
def labels_path(v: str) -> Path:
    return OUT / f"labels_{v}.parquet"


def card(v: str, d: dict) -> None:
    RES.mkdir(parents=True, exist_ok=True)
    (RES / f"modell_{v}.json").write_text(json.dumps(d, indent=2, ensure_ascii=False),
                                          encoding="utf-8")  # fmt: skip


def mask_of(v: str) -> np.ndarray:
    q = questions()
    yrs = VARIANTS.get(v, (None, None))[1]
    return np.ones(q.height, bool) if yrs is None else q["year"].is_between(*yrs).to_numpy()


def fit(v: str) -> None:
    """BERTopic wie D37/AP25: Themen aus den Vektoren (Titel + Text), Schlüsselwörter aus den
    Titeln, kein Zusammenlegen, Ausreißer = ohne Thema."""
    if labels_path(v).exists():
        log(f"fit {v}: schon vorhanden")
        return
    from bertopic import BERTopic  # noqa: PLC0415
    from bertopic.representation import KeyBERTInspired  # noqa: PLC0415
    from hdbscan import HDBSCAN  # noqa: PLC0415
    from sklearn.feature_extraction.text import CountVectorizer  # noqa: PLC0415
    from umap import UMAP  # noqa: PLC0415

    seed, yrs = VARIANTS[v]
    mask = mask_of(v)
    sub = questions().filter(pl.Series(mask))
    docs, e = sub["title"].to_list(), load_emb(mask)
    mcs = max(10, round(MCS_SHARE * len(docs)))
    log(f"fit {v}: {len(docs)} Fragen, seed {seed}, min_cluster_size {mcs}")
    t0 = time.perf_counter()
    np.random.seed(seed)
    model = BERTopic(
        embedding_model=st_model(),
        umap_model=UMAP(n_neighbors=15, n_components=5, min_dist=0.0, metric="cosine",
                        random_state=seed, low_memory=True, verbose=True),
        hdbscan_model=HDBSCAN(min_cluster_size=mcs, min_samples=MIN_SAMPLES, metric="euclidean",
                              cluster_selection_method="eom", core_dist_n_jobs=-1),
        vectorizer_model=CountVectorizer(**vectorizer_kwargs()),
        representation_model=KeyBERTInspired(),
        top_n_words=N_KEYWORDS, calculate_probabilities=False, low_memory=True, verbose=True,
    )  # fmt: skip
    topics, _ = model.fit_transform(docs, e)
    labels = np.asarray(topics, dtype=np.int64)
    ids = sorted(set(labels.tolist()) - {-1})
    kws = {k: [w for w, _ in model.get_topic(k)][:N_KEYWORDS] for k in ids}
    df = sub.select("question_id", "year").with_columns(topic_id=pl.Series(labels))
    OUT.mkdir(parents=True, exist_ok=True)
    df.write_parquet(labels_path(v))
    (INT / f"themen_{v}.json").write_text(json.dumps(
        {str(k): {"size": int((labels == k).sum()), "keywords": kws[k]} for k in ids},
        ensure_ascii=False), encoding="utf-8")  # fmt: skip
    card(v, {
        "datum": datetime.now().isoformat(timespec="seconds"), "variante": v, "sieger": SIEGER,
        "fragen": len(docs), "jahre": list(yrs) if yrs else [YEARS[0], YEARS[-1]],
        "themen": len(ids), "ausreisser": round(float(np.mean(labels == -1)), 4),
        "ausreisser_je_jahr": {str(y): round(float(s), 4) for y, s in df.group_by("year").agg(
            (pl.col("topic_id") == -1).mean()).sort("year").iter_rows()},
        "seed": seed, "embedding_modell": EMB_NAME,
        "embedding_revision": config.MODEL_REVISIONS[EMB_NAME], "embedding_prompt": EMB_PROMPT,
        "eingabe": f"Titel + Fließtext ohne Code, {config.D43_BODY_CHARS} Zeichen",
        "schluesselwoerter": "c-TF-IDF + KeyBERTInspired aus den Titeln",
        "min_cluster_size": mcs, "min_samples": MIN_SAMPLES,
        "umap": "n_neighbors=15, n_components=5, min_dist=0, cosine, low_memory",
        "hdbscan": "eom, euclidean",
        "labels_hash": hashlib.sha256(labels.tobytes()).hexdigest()[:12],
        "pakete": {p: version(p) for p in ("bertopic", "sentence-transformers", "umap-learn",
                                           "hdbscan", "scikit-learn", "torch")},
        "laufzeit_s": round(time.perf_counter() - t0, 1),
    })  # fmt: skip
    log(f"fit {v}: {len(ids)} Themen, Ausreißer {np.mean(labels == -1):.1%}, "
        f"{(time.perf_counter() - t0) / 60:.0f} min")  # fmt: skip


def centroids(e: np.ndarray, labels: np.ndarray, ids: list[int]) -> np.ndarray:
    out = np.zeros((len(ids), e.shape[1]), dtype=np.float32)
    for i, k in enumerate(ids):
        x = e[labels == k]
        c = (x / np.linalg.norm(x, axis=1, keepdims=True)).mean(axis=0)
        out[i] = c / np.linalg.norm(c)
    return out


def zuordnung() -> None:
    """Ausreißer von haupt dem Thema mit dem ähnlichsten Mittelpunkt zuordnen (D19)."""
    if labels_path("zuordnung").exists():
        log("zuordnung: schon vorhanden")
        return
    df = pl.read_parquet(labels_path("haupt"))
    labels = df["topic_id"].to_numpy().copy()
    e = load_emb()
    ids = sorted(set(labels.tolist()) - {-1})
    c = centroids(e, labels, ids)
    out = np.flatnonzero(labels == -1)
    for i in range(0, len(out), CHUNK):
        j = out[i : i + CHUNK]
        x = e[j] / np.linalg.norm(e[j], axis=1, keepdims=True)
        labels[j] = np.asarray(ids)[np.argmax(x @ c.T, axis=1)]
    df.with_columns(topic_id=pl.Series(labels)).write_parquet(labels_path("zuordnung"))
    log(f"zuordnung: {len(out)} Ausreißer zugeordnet")


def main_set() -> str:
    """Themensatz der Hauptmessung: Zuordnung, falls K8 gewonnen hat, sonst haupt."""
    return "zuordnung" if ZUORDNUNG_HAUPT else "haupt"


# ----------------------------------------------------------------------------- Ziehungen
def _norm(t: str) -> str:
    return " ".join(t.lower().split())


def src_of(v: str) -> str:
    return "haupt" if v == "zuordnung" else v


def draws_path(v: str) -> Path:
    return OUT / f"ziehung_{v}.json"


def sheets(v: str) -> None:
    """Je Thema 5 typische Fragen (am nächsten am Mittelpunkt der Kerne), 10 zufällige zum
    Benennen, 10 davon getrennte zufällige Prüffragen. Nie eine Frage aus AP25 oder eine der
    1.000 Prüffragen; keine doppelten Titel. Zuordnung: typische und Benennungsfragen von haupt,
    Prüffragen aus den Fragen des Themas nach der Zuordnung."""
    if draws_path(v).exists():
        log(f"sheets {v}: schon vorhanden")
        return
    q = questions().filter(pl.Series(mask_of(src_of(v))))
    titles = q["title"].to_list()
    blocked = (q["vergleich"] | q["pruef"]).to_numpy()
    labels = pl.read_parquet(labels_path(v))["topic_id"].to_numpy()
    rng = np.random.default_rng(SEED + list(CODE_PREFIX).index(v))
    base = json.loads(draws_path("haupt").read_text()) if v == "zuordnung" else None
    ids = sorted(set(labels.tolist()) - {-1})
    if base is None:
        e = load_emb(mask_of(v))
        c = centroids(e, labels, ids)
    out = {}
    for j, k in enumerate(ids):
        idx = np.flatnonzero((labels == k) & ~blocked)
        if base is None:
            x = e[idx] / np.linalg.norm(e[idx], axis=1, keepdims=True)
            order = idx[np.argsort(-(x @ c[j]), kind="stable")]
            typical, seen = [], set()
            for r in order:
                if _norm(titles[r]) not in seen:
                    typical.append(int(r))
                    seen.add(_norm(titles[r]))
                if len(typical) == N_TYPICAL:
                    break
            naming = []
            for r in rng.permutation(idx):
                if len(naming) == config.D43_N_NAMING:
                    break
                if _norm(titles[r]) not in seen:
                    naming.append(int(r))
                    seen.add(_norm(titles[r]))
        else:
            typical, naming = base[str(k)]["typisch"], base[str(k)]["benennen"]
            seen = {_norm(titles[r]) for r in typical + naming}
        check = []
        for r in rng.permutation(idx):
            if len(check) == config.TOPIC_CHECK_TITLES:
                break
            if _norm(titles[r]) not in seen:
                check.append(int(r))
                seen.add(_norm(titles[r]))
        out[str(k)] = {"code": f"{CODE_PREFIX[v]}{j + 1:03d}", "typisch": typical,
                       "benennen": naming, "pruefen": check}  # fmt: skip
    OUT.mkdir(parents=True, exist_ok=True)
    draws_path(v).write_text(json.dumps(out), encoding="utf-8")
    log(f"sheets {v}: {len(ids)} Themen")


# ----------------------------------------------------------------------------- Benennen
def name_task(v: str) -> str:
    return f"tf3h-namen-{src_of(v)}"


def namen(v: str) -> None:
    """Qwen benennt jedes Thema mit Prompt themen_namen_v2 (5 typische + 10 zufällige Fragen)."""
    q = questions().filter(pl.Series(mask_of(v)))
    titles, bodies = q["title"].to_list(), q["body"].to_list()
    d = json.loads(draws_path(v).read_text())
    kws = json.loads((INT / f"themen_{v}.json").read_text(encoding="utf-8"))
    items = []
    for k, r in d.items():
        parts = []
        for i, j in enumerate(r["typisch"] + r["benennen"], 1):
            b = body_excerpt(bodies[j], config.D43_NAME_BODY_CHARS)
            parts.append(f"Question {i}: {titles[j]}" + (f"\n{b}" if b else ""))  # wie AP25
        items.append((k, f"Keywords: {', '.join(kws[k]['keywords'])}\n\n" + "\n\n".join(parts)))
    if PROBE:
        items = items[:8]
    digest = model_digests().get(config.LLM_MODELS[NAMER], "unbekannt")
    run_task(name_task(v), NAMER, items, "themen_namen_v2", [], digest=digest, call=name_one)


def names(v: str) -> dict[int, str]:
    path = config.LLM_DIR / f"{name_task(v)}_{NAMER}.jsonl"
    out = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        if r["prompt"] == "themen_namen_v2" and r["kategorie"]:
            out[int(r["id"])] = r["kategorie"]
    return out


def is_named(name: str | None) -> bool:
    return name is not None and name.strip().lower() != UNCLEAR


# ----------------------------------------------------------------------------- Prüfen
def check_text(name: str, title: str, body: str | None) -> str:
    b = body_excerpt(body, config.D43_BODY_CHARS)
    return f"Topic name: {name}\nQuestion title: {title}" + (
        f"\nQuestion text (start): {b}" if b else ""
    )


def answers(task: str, key: str, prompt: str) -> dict[str, str]:
    path = config.LLM_DIR / f"{task}_{key}.jsonl"
    out = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            if r["prompt"] == prompt and r["kategorie"]:
                out[r["id"]] = r["kategorie"]
    return out


def check_items(v: str) -> pl.DataFrame:
    q = questions().filter(pl.Series(mask_of(src_of(v))))
    titles, bodies, qids = q["title"].to_list(), q["body"].to_list(), q["question_id"].to_numpy()
    d, nm = json.loads(draws_path(v).read_text()), names(src_of(v))
    rows = []
    for k, r in d.items():
        for n, j in enumerate(r["pruefen"], 1):
            name = nm.get(int(k))
            rows.append({"id": f"{k}_{qids[j]}", "code": r["code"], "topic": int(k), "nr": n,
                         "question_id": int(qids[j]), "name": name, "titel": titles[j],
                         "text": check_text(name, titles[j], bodies[j]) if is_named(name)
                         else None})  # fmt: skip
    return pl.DataFrame(rows)


def check(v: str) -> None:
    """Prüfung nach D27 mit Prompt themen_check_v2: je Thema 10 Prüffragen, beide Modelle."""
    it = check_items(v).filter(pl.col("text").is_not_null())
    items = list(zip(it["id"], it["text"], strict=True))[: 10 if PROBE else None]
    digests = model_digests()
    for key in CHECKERS:
        run_task(f"tf3h-check-{v}", key, items, "themen_check_v2", ("yes", "no"),
                 digest=digests.get(config.LLM_MODELS[key], "unbekannt"))  # fmt: skip
    check_table(v).write_csv(TOPIC_DIR / f"llm_themen_check_{v}.csv", separator=";",
                             include_bom=True)  # fmt: skip


def check_table(v: str) -> pl.DataFrame:
    it = check_items(v)
    a, b = (answers(f"tf3h-check-{v}", k, "themen_check_v2") for k in CHECKERS)
    TOPIC_DIR.mkdir(parents=True, exist_ok=True)
    return it.drop("text").with_columns(
        fit_a=pl.col("id").replace_strict(a, default=None) == "yes",
        fit_b=pl.col("id").replace_strict(b, default=None) == "yes",
    ).with_columns(  # Name „unclear“: nicht bestanden
        pl.when(pl.col("name").is_not_null()
                & (pl.col("name").str.strip_chars().str.to_lowercase() != UNCLEAR))
        .then(pl.col(c)).otherwise(False).alias(c) for c in ("fit_a", "fit_b")
    )  # fmt: skip


# ----------------------------------------------------------------------------- Prüffragen
def fragen() -> None:
    """Die 1.000 Prüffragen: passt die Frage zum Namen ihres Themas (beide Modelle, haupt und
    Zuordnung)? Wahltest (Phi-4): eigenes Thema unter den 5 ähnlichsten benannten Themen?"""
    q = questions()
    titles, bodies, qids = q["title"].to_list(), q["body"].to_list(), q["question_id"].to_numpy()
    nm = names("haupt")
    rows = np.flatnonzero(q["pruef"].to_numpy())
    items = {}
    for v in ("haupt", "zuordnung"):
        lab = pl.read_parquet(labels_path(v))["topic_id"].to_numpy()
        for r in rows:
            k = int(lab[r])
            if is_named(nm.get(k)):
                items[f"{k}_{qids[r]}"] = check_text(nm[k], titles[r], bodies[r])
    items = list(items.items())[: 10 if PROBE else None]
    digests = model_digests()
    for key in CHECKERS:
        run_task("tf3h-fragen", key, items, "themen_check_v2", ("yes", "no"),
                 digest=digests.get(config.LLM_MODELS[key], "unbekannt"))  # fmt: skip
    ch = choice_items()
    run_task("tf3h-wahl", CHOICE_MODEL, list(zip(ch["id"], ch["text"], strict=True))[
        : 10 if PROBE else None], "themen_wahl", tuple("ABCDE"),
        digest=digests.get(config.LLM_MODELS[CHOICE_MODEL], "unbekannt"))  # fmt: skip


def choice_items() -> pl.DataFrame:
    q = questions()
    titles, bodies, qids = q["title"].to_list(), q["body"].to_list(), q["question_id"].to_numpy()
    core = pl.read_parquet(labels_path("haupt"))["topic_id"].to_numpy()
    lab = pl.read_parquet(labels_path(main_set()))["topic_id"].to_numpy()
    nm = names("haupt")
    ok = {k for k, v in nm.items() if is_named(v)}
    ids = sorted(set(core.tolist()) - {-1})
    c = centroids(load_emb(), core, ids)
    sim, pos = c @ c.T, {k: i for i, k in enumerate(ids)}
    out = []
    for r in np.flatnonzero(q["pruef"].to_numpy()):
        k = int(lab[r])
        if k not in ok:
            continue
        order = [ids[j] for j in np.argsort(-sim[pos[k]], kind="stable") if ids[j] != k]
        opts = [k, *[j for j in order if j in ok][: config.D43_CHOICE_OPTIONS - 1]]
        perm = np.random.default_rng(SEED + 20 + int(qids[r])).permutation(len(opts))
        opts = [opts[i] for i in perm]
        b = body_excerpt(bodies[r], config.D43_BODY_CHARS)
        txt = (
            f"Question title: {titles[r]}"
            + (f"\nQuestion text (start): {b}" if b else "")
            + "\n\nTopics:\n"
            + "\n".join(f"{'ABCDE'[i]}. {nm[o]}" for i, o in enumerate(opts))
        )
        out.append({"id": f"w{qids[r]}_{k}", "question_id": int(qids[r]), "topic": k,
                    "richtig": "ABCDE"[opts.index(k)], "text": txt})  # fmt: skip
    return pl.DataFrame(out)


# ----------------------------------------------------------------------------- KI
def ki_themen() -> None:
    """Qwen und Phi-4 stufen jedes benannte Thema ein: generative KI / anderes ML / keine KI
    (Prompt ki_thema_v3; Name, Schlüsselwörter, 5 typische Titel)."""
    digests = model_digests()
    for v in ("haupt", "post"):
        q = questions().filter(pl.Series(mask_of(v)))
        titles = q["title"].to_list()
        d, nm = json.loads(draws_path(v).read_text()), names(v)
        kws = json.loads((INT / f"themen_{v}.json").read_text(encoding="utf-8"))
        items = []
        for k, r in d.items():
            if not is_named(nm.get(int(k))):
                continue
            typ = "\n".join(f"{i}. {titles[j]}" for i, j in enumerate(r["typisch"], 1))
            items.append(
                (
                    k,
                    f"Topic name: {nm[int(k)]}\n"
                    f"Keywords: {', '.join(kws[k]['keywords'])}\nTypical titles:\n{typ}",
                )
            )
        items = items[: 8 if PROBE else None]
        for key in CHECKERS:
            run_task(f"tf3h-ki-thema-{v}", key, items, "ki_thema_v3", KI_THEMA_CATS,
                     digest=digests.get(config.LLM_MODELS[key], "unbekannt"))  # fmt: skip


def ki_theme_table(v: str) -> pl.DataFrame:
    d = json.loads(draws_path(v).read_text())
    a, b = (answers(f"tf3h-ki-thema-{v}", k, "ki_thema_v3") for k in CHECKERS)
    return pl.DataFrame(
        {
            "topic_id": [int(k) for k in d],
            "ki_a": [a.get(k) for k in d],
            "ki_b": [b.get(k) for k in d],
        }
    ).with_columns(
        ki=pl.when(pl.col("ki_a") == pl.col("ki_b")).then("ki_a").otherwise(pl.lit("uneinig"))
    )


def ki_check() -> None:
    """Alle Treffer der Wortliste (D37, `topics_all/ki_treffer.parquet`, eingabeunabhängig)
    ordnen Qwen und Phi-4 neu ein (Prompt ki_erwaehnung v1, auf dem PC); Ministral prüft 100
    zufällige Konsensfälle (wie D30)."""
    items = m20().ki_items()[: 8 if PROBE else None]
    digests = model_digests()
    res = {}
    for key in CHECKERS:
        res[key] = run_task("tf3h-ki-erwaehnung", key, items, "ki_erwaehnung", KI_CATS,
                            digest=digests.get(config.LLM_MODELS[key], "unbekannt"))  # fmt: skip
    KI_DIR.mkdir(parents=True, exist_ok=True)
    for k, df in res.items():
        df.write_csv(KI_DIR / f"llm_ki_erwaehnung_{k}.csv", separator=";", include_bom=True)
    a, b = (res[k] for k in CHECKERS)
    cons = (
        a.join(b, on="id", suffix="_b")
        .filter(pl.col("kategorie").is_not_null() & (pl.col("kategorie") == pl.col("kategorie_b")))
        .sort("id")
    )
    n = min(config.PRUEF_FRAGEN_N, cons.height)
    sample = cons.sample(n, seed=SEED + 30, shuffle=True).sort("id")
    text = dict(items)
    k = config.LLM_CHECKER
    pr = run_task("tf3h-ki-erwaehnung-pruef", k, [(i, text[i]) for i in sample["id"]],
                  "ki_erwaehnung", KI_CATS,
                  digest=digests.get(config.LLM_MODELS[k], "unbekannt"))  # fmt: skip
    j = (
        sample.select("id", "kategorie")
        .join(pr.select("id", pl.col("kategorie").alias("p")), on="id")
        .filter(pl.col("p").is_not_null())
    )
    try:
        cmp = compare(j["p"].to_list(), j["kategorie"].to_list(), list(KI_CATS))
    except IndexError:  # alle Fälle in einer Klasse: κ nicht bestimmbar (nur in der Probe)
        nan = float("nan")
        cmp = {"kappa": nan, "ci_low": nan, "ci_high": nan,
               "uebereinstimmung": float((j["p"] == j["kategorie"]).mean())}  # fmt: skip
    out = {"stichprobe": n, "gueltig": j.height, "kappa": cmp["kappa"], "ci_low": cmp["ci_low"],
           "ci_high": cmp["ci_high"], "uebereinstimmung": cmp["uebereinstimmung"],
           "bestaetigt": bool(questions_confirmed(cmp)),
           "modell": config.LLM_MODELS[k]}  # fmt: skip
    RES.mkdir(parents=True, exist_ok=True)
    (RES / "ki_pruefung.json").write_text(json.dumps(out, indent=2, ensure_ascii=False))
    log(f"ki-check: {len(items)} Treffer, Prüfinstanz κ = {cmp['kappa']:.2f}")


# ----------------------------------------------------------------------------- Auswertung
def year_shares(df: pl.DataFrame) -> pl.DataFrame:
    n_year = df.group_by("year").len("n_year")
    return (df.group_by("year", "topic_id").len("n").join(n_year, on="year")
            .with_columns(share=pl.col("n") / pl.col("n_year")))  # fmt: skip


def change_table(df: pl.DataFrame) -> pl.DataFrame:
    wide = (
        year_shares(df)
        .pivot(on="year", index="topic_id", values="share")
        .with_columns(pl.exclude("topic_id").fill_null(0.0))
    )
    pre = [str(y) for y in YEARS if y <= BASE and str(y) in wide.columns]
    post = [str(y) for y in YEARS if y > BASE and str(y) in wide.columns]
    return wide.with_columns(
        a=pl.col(str(BASE)), b=pl.col(str(POST)), delta=pl.col(str(POST)) - pl.col(str(BASE)),
        vorher=pl.mean_horizontal(pre), nachher=pl.mean_horizontal(post),
    ).with_columns(diff=pl.col("nachher") - pl.col("vorher"),
                   rel=(pl.col(str(POST)) / pl.col(str(BASE)) - 1))  # fmt: skip


def question_quality(v: str) -> dict:
    """„Richtig eingeordnet“ an den Prüffragen, je Zeitraum und gewichtet auf alle Fragen."""
    q = questions()
    lab = pl.read_parquet(labels_path(v)).with_columns(pruef=q["pruef"])
    a, b = (answers("tf3h-fragen", k, "themen_check_v2") for k in CHECKERS)
    nm = names("haupt")
    ev = lab.filter("pruef").with_columns(
        id=pl.format("{}_{}", "topic_id", "question_id"),
        has_topic=pl.col("topic_id").is_in([k for k, n in nm.items() if is_named(n)]),
    ).with_columns(fit_a=pl.col("id").replace_strict(a, default=None) == "yes",
                   fit_b=pl.col("id").replace_strict(b, default=None) == "yes")  # fmt: skip
    out = {}
    for name, f in (("2015_2022", pl.col("year") <= BASE), ("2023_2026", pl.col("year") > BASE)):
        out[name] = correct_share(ev.filter(f))
    w_pre = float((q["year"] <= BASE).mean())
    out["gewichtet_alle"] = (w_pre * out["2015_2022"]["anteil_richtig"]
                             + (1 - w_pre) * out["2023_2026"]["anteil_richtig"])  # fmt: skip
    return out


def criterion_d43(fq: dict) -> bool:
    """D43 Teil B: Hauptmessung, wenn in beiden Zeiträumen ≥ 70 % richtig eingeordnet sind."""
    return all(fq[p]["anteil_richtig"] >= config.D43_MIN_RICHTIG
               for p in ("2015_2022", "2023_2026"))  # fmt: skip


def trennschaerfe() -> float:
    ch = choice_items().with_columns(
        p=pl.col("id").replace_strict(answers("tf3h-wahl", CHOICE_MODEL, "themen_wahl"),
                                      default=None))  # fmt: skip
    return float((ch["p"] == ch["richtig"]).fill_null(False).mean())


def zwischenhalt() -> None:
    """Halt nach Stufe 2 (D43 Teil B): Güte an den 1.000 frischen Prüffragen, bevor die langen
    Prüfungen laufen. Kriterium nicht erfüllt → Abbruch mit Fehlercode, Rücksprache."""
    fq = question_quality(main_set())
    ok = criterion_d43(fq)
    out = {"datum": datetime.now().isoformat(timespec="seconds"), "hauptmessung": main_set(),
           "kriterium": f"beide Zeiträume ≥ {config.D43_MIN_RICHTIG:.0%} richtig eingeordnet",
           "erfuellt": ok, "fragen": fq, "trennschaerfe": trennschaerfe(),
           "gegenprobe_haupt": question_quality("haupt")}  # fmt: skip
    RES.mkdir(parents=True, exist_ok=True)
    (RES / "zwischenhalt.json").write_text(json.dumps(out, indent=2, ensure_ascii=False),
                                           encoding="utf-8")  # fmt: skip
    log("zwischenhalt: richtig eingeordnet 2015–2022 "
        f"{fq['2015_2022']['anteil_richtig']:.1%}, 2023–2026 "
        f"{fq['2023_2026']['anteil_richtig']:.1%}, Trennschärfe {out['trennschaerfe']:.1%} → "
        + ("weiter mit Stufe 3" if ok else "HALT: Kriterium nicht erfüllt"))  # fmt: skip
    if not ok and not PROBE:
        sys.exit(2)


def evaluate() -> None:
    RES.mkdir(parents=True, exist_ok=True)
    q = questions()
    summ: dict = {"datum": datetime.now().isoformat(timespec="seconds"), "fragen": q.height,
                  "sieger_ap25": SIEGER, "hauptmessung": main_set()}  # fmt: skip
    main = pl.read_parquet(labels_path(main_set()))
    nm = names("haupt")
    d = json.loads(draws_path("haupt").read_text())
    kws = json.loads((INT / "themen_haupt.json").read_text(encoding="utf-8"))
    tp = topic_pass(check_table(main_set()).select("topic", "fit_a", "fit_b"))
    ki = ki_theme_table("haupt")
    tab = (pl.DataFrame({"topic_id": [int(k) for k in d], "code": [r["code"] for r in d.values()],
                         "name": [nm.get(int(k)) for k in d],
                         "keywords": [", ".join(kws[k]["keywords"]) for k in d]})
           .join(tp.rename({"topic": "topic_id"}), on="topic_id", how="left")
           .join(ki.select("topic_id", "ki"), on="topic_id", how="left")
           .join(change_table(main), on="topic_id", how="left")
           .with_columns(bestanden=pl.col("bestanden").fill_null(False))
           .sort("delta", descending=True))  # fmt: skip
    tab.write_csv(RES / "themen_haupt.csv")
    year_shares(main).sort("year", "topic_id").write_csv(OUT / "themen_anteile.csv")
    cov = main.group_by("year").agg((pl.col("topic_id") >= 0).mean()).sort("year")
    summ["haupt"] = {
        "themen": tab.height, "bestanden": int(tab["bestanden"].sum()),
        "anteil_bestanden": round(float(tab["bestanden"].mean()), 4),
        "kriterium_erfuellt": float(tab["bestanden"].mean()) >= 0.8,
        "mittlere_passung": round(float(((tab["n_a"] + tab["n_b"]) / (2 * tab["n"])).mean()), 4),
        "unclear": sum(not is_named(n) for n in tab["name"]),
        "namen_eindeutig": round(unique_name_share([n or UNCLEAR for n in tab["name"]]), 4),
        "abdeckung_je_jahr": {str(y): round(c, 4) for y, c in cov.iter_rows()},
        "fragen": question_quality(main_set()),
        "ki_themen": {c: int((tab["ki"] == c).sum()) for c in (*KI_THEMA_CATS, "uneinig")},
    }  # fmt: skip
    summ["haupt"]["trennschaerfe"] = round(trennschaerfe(), 4)
    summ["haupt"]["kriterium_d43"] = criterion_d43(summ["haupt"]["fragen"])
    other = "haupt" if ZUORDNUNG_HAUPT else "zuordnung"
    tpo = topic_pass(check_table(other).select("topic", "fit_a", "fit_b"))
    summ[f"gegenprobe_{other}"] = {"bestanden": int(tpo["bestanden"].sum()), "themen": tpo.height,
                                   "fragen": question_quality(other)}  # fmt: skip
    from sklearn.metrics import adjusted_rand_score  # noqa: PLC0415

    if labels_path("seed2").exists():
        s2 = pl.read_parquet(labels_path("haupt")).join(pl.read_parquet(labels_path("seed2"))
                                                        .select("question_id", s="topic_id"),
                                                        on="question_id")  # fmt: skip
        both = s2.filter((pl.col("topic_id") >= 0) & (pl.col("s") >= 0))
        summ["stabilitaet_seed2"] = {
            "ari_alle": round(float(adjusted_rand_score(s2["topic_id"], s2["s"])), 3),
            "ari_beide_mit_thema": round(float(adjusted_rand_score(both["topic_id"],
                                                                   both["s"])), 3)}  # fmt: skip
    # Modell 2023–2026
    post = pl.read_parquet(labels_path("post"))
    tpp = topic_pass(check_table("post").select("topic", "fit_a", "fit_b"))
    kp = ki_theme_table("post")
    nmp = names("post")
    tab_p = (post.filter(pl.col("topic_id") >= 0).group_by("topic_id").len("fragen")
             .join(tpp.rename({"topic": "topic_id"}), on="topic_id", how="left")
             .join(kp.select("topic_id", "ki"), on="topic_id", how="left")
             .with_columns(name=pl.col("topic_id").replace_strict(nmp, default=None))
             .sort("fragen", descending=True))  # fmt: skip
    tab_p.write_csv(RES / "themen_post.csv")
    summ["post"] = {
        "themen": tab_p.height,
        "bestanden": int(tab_p["bestanden"].fill_null(False).sum()),
        "ausreisser": round(float((post["topic_id"] == -1).mean()), 4),
        "ki_themen": {c: int((tab_p["ki"] == c).sum()) for c in KI_THEMA_CATS},
    }
    # KI je Jahr: Tags, Wortliste (+ Einordnung), KI-Themen (generativ / anderes ML)
    qa = load_questions(["question_id", "year", "is_classic", "n_ai_tags"]).filter(
        pl.col("is_classic") & pl.col("year").is_in(YEARS))  # fmt: skip
    hits = pl.read_parquet(m20().OUT_P / "ki_treffer.parquet")
    a, b = (answers("tf3h-ki-erwaehnung", k, "ki_erwaehnung") for k in CHECKERS)
    kc = pl.DataFrame({"question_id": [int(i) for i in a], "ka": list(a.values())}).join(
        pl.DataFrame({"question_id": [int(i) for i in b], "kb": list(b.values())}),
        on="question_id").with_columns(konsens=pl.when(pl.col("ka") == pl.col("kb"))
                                       .then("ka").otherwise(pl.lit("uneinig")))  # fmt: skip
    gen = tab.filter(pl.col("ki") == "genai")["topic_id"].to_list()
    ml = tab.filter(pl.col("ki") == "ml")["topic_id"].to_list()
    qq = (qa.join(main.select("question_id", "topic_id"), on="question_id")
          .join(hits.select("question_id", treffer=pl.lit(True)), on="question_id", how="left")
          .join(kc.select("question_id", "konsens"), on="question_id", how="left")
          .with_columns(treffer=pl.col("treffer").fill_null(False)))  # fmt: skip
    ki_year = qq.group_by("year").agg(
        n=pl.len(), tags=(pl.col("n_ai_tags") > 0).mean(), treffer=pl.col("treffer").mean(),
        thema=(pl.col("konsens") == "topic").mean(),
        hilfe=(pl.col("konsens") == "assistant").mean(),
        erwaehnt=(pl.col("konsens") == "mention").mean(),
        themen_genai=pl.col("topic_id").is_in(gen).mean(),
        themen_ml=pl.col("topic_id").is_in(ml).mean(),
    ).sort("year")  # fmt: skip
    ki_year.write_csv(OUT / "ki_anteile.csv")
    summ["ki_je_jahr"] = ki_year.to_dicts()
    if (RES / "ki_pruefung.json").exists():
        summ["ki_pruefung"] = json.loads((RES / "ki_pruefung.json").read_text())
    (RES / "zusammenfassung.json").write_text(json.dumps(summ, indent=2, ensure_ascii=False),
                                              encoding="utf-8")  # fmt: skip
    write_report(summ, tab, tab_p, ki_year)
    log("eval: fertig → results/topics_d43/bericht.md")


def _p(x, d: int = 1) -> str:
    return "–" if x is None or x != x else f"{100 * x:.{d}f}".replace(".", ",") + " %"


def write_report(summ: dict, tab: pl.DataFrame, tab_p: pl.DataFrame, ki_year: pl.DataFrame):
    h = summ["haupt"]
    fq = h["fragen"]
    ok = "erfüllt" if h["kriterium_erfuellt"] else "nicht erfüllt"
    ok43 = ("erfüllt → Hauptmessung" if h["kriterium_d43"]
            else "**nicht erfüllt** – Themen nur als Hinweis")  # fmt: skip
    L = [
        "# Themen aller Fragen aus Titel + Text und KI als Thema (D43, AP26)", "",
        f"Erzeugt {datetime.now():%d.%m.%Y %H:%M}. {summ['fragen']:,}".replace(",", ".")
        + f" klassische Fragen 2015–2026, keine Stichprobe. Sieger des Vergleichs AP25: "
        f"{SIEGER}; Hauptmessung: {main_set()}. Vektoren {EMB_NAME}; Namen Qwen3.5-9B "
        "(themen_namen_v2); Prüfung Qwen3.5-9B und Phi-4 (themen_check_v2), Wahltest Phi-4. "
        "**Modellurteile, keine menschliche Prüfung (D30).**", "",
        "## Güte", "",
        f"- **Kriterium D43 Teil B** (in beiden Zeiträumen ≥ "
        f"{_p(config.D43_MIN_RICHTIG, 0)} der Prüffragen richtig eingeordnet): {ok43}.",
        f"- Themen: {h['themen']}, bestanden nach D27 (beide ≥ 8/10): {h['bestanden']} "
        f"({_p(h['anteil_bestanden'])}); früheres Kriterium ≥ 80 % der Themen (D27/D37): {ok}; "
        "berichtet je Thema (Spalte „bestanden“). „unclear“: "
        f"{h['unclear']}; eindeutige Namen: {_p(h['namen_eindeutig'])}.",
        f"- Richtig eingeordnet (Prüffragen, beide Modelle „passt“): 2015–2022 "
        f"{_p(fq['2015_2022']['anteil_richtig'])} [{_p(fq['2015_2022']['ci_low'])}; "
        f"{_p(fq['2015_2022']['ci_high'])}], 2023–2026 {_p(fq['2023_2026']['anteil_richtig'])} "
        f"[{_p(fq['2023_2026']['ci_low'])}; {_p(fq['2023_2026']['ci_high'])}], gewichtet "
        f"{_p(fq['gewichtet_alle'])}. Trennschärfe (Wahl aus 5): {_p(h['trennschaerfe'])}.",
        "- Abdeckung je Jahr: " + ", ".join(f"{y}: {_p(c, 0)}"
                                            for y, c in h["abdeckung_je_jahr"].items()) + ".",
    ]  # fmt: skip
    for k, g in summ.items():
        if k.startswith("gegenprobe_"):
            L.append(
                f"- Gegenprobe {k[11:]}: {g['bestanden']}/{g['themen']} Themen bestanden; "
                f"richtig eingeordnet gewichtet {_p(g['fragen']['gewichtet_alle'])}."
            )
    if "stabilitaet_seed2" in summ:
        s = summ["stabilitaet_seed2"]
        L.append(
            f"- Zweiter Seed: ARI {s['ari_beide_mit_thema']:.3f} (beide mit Thema), ".replace(
                ".", ","
            )
            + f"{s['ari_alle']:.3f} (alle).".replace(".", ",", 1)
        )
    big = tab.filter((pl.col("a") >= MIN_SHARE_CHANGE) | (pl.col("b") >= MIN_SHARE_CHANGE))
    L += [
        "",
        "## Größte Themen 2022 → 2024 (Anteil an allen Fragen, Themen mit ≥ 0,5 %)",
        "",
        "| Code | Name | 2022 | 2024 | Δ (Pp.) | bestanden | KI |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in (
        pl.concat([big.head(12), big.tail(12)])
        .unique("code", keep="first", maintain_order=True)
        .to_dicts()
    ):
        L.append(f"| {r['code']} | {r['name']} | {_p(r['a'])} | {_p(r['b'])} | "
                 f"{100 * r['delta']:+.2f}".replace(".", ",") + f" | "
                 f"{'ja' if r['bestanden'] else 'nein'} | {r['ki'] or ''} |")  # fmt: skip
    L += [
        "",
        "## Modell nur 2023–2026: größte Themen",
        "",
        "| Name | Fragen | bestanden | KI |",
        "|---|---|---|---|",
    ]
    for r in tab_p.head(15).to_dicts():
        L.append(
            f"| {r['name']} | {r['fragen']} | {'ja' if r['bestanden'] else 'nein'} | "
            f"{r['ki'] or ''} |"
        )
    L += [
        "",
        "## KI je Jahr (Anteile an allen Fragen)",
        "",
        "| Jahr | Fragen | KI-Tags | Wortliste | KI ist Thema | KI als Hilfe | nur erwähnt | "
        "Themen gen. KI | Themen anderes ML |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for r in ki_year.to_dicts():
        L.append(f"| {r['year']} | {r['n']} | {_p(r['tags'], 2)} | {_p(r['treffer'], 2)} | "
                 f"{_p(r['thema'], 2)} | {_p(r['hilfe'], 2)} | {_p(r['erwaehnt'], 2)} | "
                 f"{_p(r['themen_genai'], 2)} | {_p(r['themen_ml'], 2)} |")  # fmt: skip
    if "ki_pruefung" in summ:
        p = summ["ki_pruefung"]
        L += [
            "",
            f"Prüfinstanz {p['modell']} auf {p['gueltig']} Konsensfällen: κ = "
            f"{p['kappa']:.2f} → {'bestätigt' if p['bestaetigt'] else 'nicht bestätigt'}.",
        ]
    (RES / "bericht.md").write_text("\n".join(L) + "\n", encoding="utf-8")


# ----------------------------------------------------------------------------- Ablauf
STUFEN = {  # D43 Teil B; geschätzt auf dem PC (RTX 5070 Ti), siehe plan.md AP26
    # Stufe 1 (≈ 2 h 50 min): Vektoren und Themenmodelle (GPU + CPU)
    "stufe1": [("daten",), ("embed",), ("fit", "haupt"), ("zuordnung",), ("fit", "post"),
               ("fit", "seed2"), ("sheets", "haupt"), ("sheets", "zuordnung"), ("sheets", "post")],
    # Stufe 2 (≈ 40 min): Namen und Prüffragen, dann Zwischenhalt mit Kriterium
    "stufe2": [("namen", "haupt"), ("fragen",), ("zwischenhalt",)],
    # Stufe 3 (≈ 5 h): Prüfung je Thema (D27), Modell 2023–2026, KI, Auswertung
    "stufe3": [("namen", "post"), ("check", "zuordnung"), ("check", "haupt"), ("check", "post"),
               ("ki-themen",), ("ki-check",), ("eval",)],
}  # fmt: skip
STEPS = {"daten": questions, "embed": embed, "fit": fit, "zuordnung": zuordnung,
         "sheets": sheets, "namen": namen, "check": check, "fragen": fragen,
         "zwischenhalt": zwischenhalt, "ki-themen": ki_themen, "ki-check": ki_check,
         "eval": evaluate}  # fmt: skip


def run_steps(steps: list[tuple[str, ...]]) -> None:
    """Jeder Schritt in einem eigenen Prozess (gibt den Speicher danach frei)."""
    for step in steps:
        log(f"=== {' '.join(step)}")
        t0 = time.perf_counter()
        subprocess.run([sys.executable, __file__, *step], check=True)
        log(f"=== {' '.join(step)} fertig ({(time.perf_counter() - t0) / 60:.1f} min)")


if __name__ == "__main__":
    args = sys.argv[1:] or ["all"]
    if args[0] == "all":  # nur für die Technikprobe; der Hauptlauf läuft in Blöcken ≤ 10 h
        run_steps([s for st in STUFEN.values() for s in st])
    elif args[0] in STUFEN:
        run_steps([s for a in args for s in STUFEN[a]])  # z. B. „stufe1 stufe2“
    else:
        STEPS[args[0]](*args[1:])
