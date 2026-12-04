"""AP25 (D43, Teil A): Modellvergleich für TF3 auf einer Stichprobe, bevor der Hauptlauf startet.

Alle Kandidaten arbeiten auf denselben 100.000 zufälligen klassischen Fragen 2015–2026 und werden
an denselben 400 Fragen geprüft. Verglichen werden die Eingabe (nur Titel / Titel + Text), das
Vektormodell (Qwen3-Embedding-0.6B, gte-modernbert-base, all-MiniLM-L6-v2), das Verfahren
(BERTopic, FASTopic, BERTopic mit zugeordneten Ausreißern) und die Benennung (themen_namen v1/v2).
Geprüft wird bei allen gleich: Prompt themen_check v2 (Name + Titel + Anfang des Texts), Qwen und
Phi-4 unabhängig. Regeln und Auswahl stehen vor dem Lauf in D43 (docs/entscheidungen.md).

uv run --group topics python scripts/26_tf3_vergleich.py all
Einzelschritte (fertige Teile werden übersprungen):
  stichprobe | embed | fit | sheets | namen | check | wahl | eval
Technikprobe (eigener Ordner, keine Projektdateien): SOV_TF3V_PROBE=3000 SOV_TF3V_DIR=<pfad>
"""

import hashlib
import json
import os
import sys
import time
from datetime import datetime
from importlib.metadata import version
from pathlib import Path

import numpy as np
import polars as pl

from sov import config
from sov.agreement import kappa_ci
from sov.device import torch_device
from sov.io import load_questions, load_texts
from sov.llm import model_digests, name_one, run_task
from sov.topics.core import N_KEYWORDS, vectorizer_kwargs
from sov.topics.evaluate import correct_share, pick_winner, topic_pass, unique_name_share
from sov.topics.text_input import body_excerpt, question_text

PROBE = int(os.environ.get("SOV_TF3V_PROBE", "0"))
if PROBE:  # Technikprobe: alles in einen eigenen Ordner
    _base = Path(os.environ["SOV_TF3V_DIR"])
    INT, OUT, RES = _base / "interim", _base / "processed", _base / "results"
    config.LLM_DIR = _base / "llm"
else:
    INT = config.INTERIM_DIR / "tf3_vergleich"
    OUT = config.PROCESSED_DIR / "tf3_vergleich"
    RES = config.RESULTS_DIR / "tf3_vergleich"

YEARS = [y for y in config.YEARS if y >= config.TREND_START]  # 2015–2026
N = PROBE or config.D43_PILOT_N
EVAL_N = 40 if PROBE else config.D43_EVAL_N
EVAL_TOPICS = 3 if PROBE else config.D43_EVAL_TOPICS
MCS_SHARE, MIN_SAMPLES = 0.0005, 10  # wie D37
N_TYPICAL = 5
CHECKERS = list(config.LLM_CODERS)  # qwen, phi
NAMER = "qwen"
UNCLEAR = "unclear"
SEED = config.SEED + 300  # Stichprobe; Prüffragen + 1, Ziehungen + 10…, Themenauswahl + 20…

EMB = {  # Vektoren: Modell, Anweisung, Eingabe, fp16, Stapelgröße (gemessen 04.12.2026)
    "qwen_titel": (config.EMBEDDING_MODEL_D37, config.EMBEDDING_PROMPT_D37, "title", True, 64),
    "qwen_text": (config.EMBEDDING_MODEL_D37, config.EMBEDDING_PROMPT_D43, "text", True, 32),
    "gte_text": (config.EMBEDDING_MODEL_GTE, None, "text", True, 128),
    "minilm_text": (config.EMBEDDING_MODEL, None, "text", False, 128),
}
CLUST = {  # Gruppierung: (Vektoren, Verfahren)
    "qwen_titel-bt": ("qwen_titel", "bertopic"),
    "qwen_text-bt": ("qwen_text", "bertopic"),
    "gte_text-bt": ("gte_text", "bertopic"),
    "minilm_text-bt": ("minilm_text", "bertopic"),
    "qwen_text-ft": ("qwen_text", "fastopic"),
    "qwen_text-zu": ("qwen_text", "zuordnung"),  # Ausreißer aus qwen_text-bt zugeordnet (D19)
}
KAND = {  # Kandidat: (Gruppierung, Benennung); Reihenfolge = Nähe zu D37
    "K1": ("qwen_titel-bt", "v1"),
    "K2": ("qwen_titel-bt", "v2"),
    "K3": ("qwen_text-bt", "v1"),
    "K4": ("qwen_text-bt", "v2"),
    "K5": ("gte_text-bt", "v2"),
    "K6": ("minilm_text-bt", "v2"),
    "K7": ("qwen_text-ft", "v2"),
    "K8": ("qwen_text-zu", "v2"),
}
NAME_PROMPT = {"v1": "themen_namen", "v2": "themen_namen_v2"}
CHECK_PROMPT = "themen_check_v2"


def log(msg: str) -> None:
    print(f"[{datetime.now():%d.%m. %H:%M:%S}] {msg}", flush=True)


def base_of(ck: str) -> str:
    """Gruppierung, deren Kerne Namen und typische Fragen liefern (Zuordnung: BERTopic-Kerne)."""
    return "qwen_text-bt" if ck == "qwen_text-zu" else ck


# ----------------------------------------------------------------------------- Stichprobe
def sample() -> pl.DataFrame:
    path = INT / "stichprobe.parquet"
    if path.exists():
        return pl.read_parquet(path)
    q = load_questions(["question_id", "year", "is_classic", "title"], canonical_tags=False)
    q = q.filter(pl.col("is_classic") & pl.col("year").is_in(YEARS)).sort("question_id")
    s = q.sample(N, seed=SEED).sort("question_id").select("question_id", "year", "title")
    body = (
        load_texts(["question_id", "body_text"])
        .join(s.select("question_id").lazy(), on="question_id", how="semi")
        .collect()
    )
    s = s.join(body, on="question_id", how="left", maintain_order="left")
    s = s.with_columns(
        text=pl.Series([question_text(t, b, config.D43_BODY_CHARS)
                        for t, b in zip(s["title"], s["body_text"], strict=True)]),
    )  # fmt: skip
    ev = set(s.sample(EVAL_N, seed=SEED + 1)["question_id"].to_list())
    s = s.with_columns(eval=pl.col("question_id").is_in(list(ev)))
    INT.mkdir(parents=True, exist_ok=True)
    s.write_parquet(path)
    log(f"stichprobe: {s.height} Fragen, {EVAL_N} Prüffragen, "
        f"{s.filter(pl.col('year') > config.BASE_YEAR).height} aus 2023–2026")  # fmt: skip
    return s


# ----------------------------------------------------------------------------- Vektoren
def st_model(key: str):
    import torch  # noqa: PLC0415
    from sentence_transformers import SentenceTransformer  # noqa: PLC0415

    name, _p, _f, fp16, _b = EMB[key]
    kw = {"model_kwargs": {"torch_dtype": torch.float16}} if fp16 else {}
    m = SentenceTransformer(name, device=torch_device(), revision=config.MODEL_REVISIONS[name],
                            **kw)  # fmt: skip
    m.max_seq_length = config.D43_MAX_SEQ
    return m


def emb_path(key: str) -> Path:
    return INT / f"emb_{key}.npy"


def load_emb(key: str) -> np.ndarray:
    return np.load(emb_path(key)).astype(np.float32)


def embed() -> None:
    import torch  # noqa: PLC0415

    s = sample()
    for key, (name, prompt, field, _fp16, batch) in EMB.items():
        if emb_path(key).exists():
            continue
        t0 = time.perf_counter()
        m = st_model(key)
        e = m.encode(s[field].to_list(), batch_size=batch, prompt=prompt)
        np.save(emb_path(key), e.astype(np.float16))
        dt = time.perf_counter() - t0
        (INT / f"emb_{key}.json").write_text(json.dumps({
            "modell": name, "revision": config.MODEL_REVISIONS[name], "anweisung": prompt,
            "eingabe": field, "max_seq_length": config.D43_MAX_SEQ, "fragen": s.height,
            "laufzeit_s": round(dt, 1), "je_sekunde": round(s.height / dt, 1),
            "geraet": torch_device(),
        }, ensure_ascii=False, indent=2), encoding="utf-8")  # fmt: skip
        log(f"embed {key}: {e.shape} in {dt / 60:.1f} min ({s.height / dt:.0f}/s)")
        del m
        torch.cuda.empty_cache() if torch.cuda.is_available() else None


# ----------------------------------------------------------------------------- Gruppierung
def labels_path(ck: str) -> Path:
    return INT / f"labels_{ck}.parquet"


def keywords_path(ck: str) -> Path:
    return INT / f"themen_{ck}.json"


def card(ck: str, d: dict) -> None:
    RES.mkdir(parents=True, exist_ok=True)
    (RES / f"modell_{ck}.json").write_text(json.dumps(d, ensure_ascii=False, indent=2),
                                           encoding="utf-8")  # fmt: skip


def save_labels(ck: str, s: pl.DataFrame, labels: np.ndarray, kws: dict, extra: dict) -> None:
    s.select("question_id", "year").with_columns(topic_id=pl.Series(labels)).write_parquet(
        labels_path(ck)
    )
    ids = sorted(set(labels.tolist()) - {-1})
    sizes = {k: int((labels == k).sum()) for k in ids}
    keywords_path(ck).write_text(json.dumps(
        {str(k): {"size": sizes[k], "keywords": kws.get(k, [])} for k in ids},
        ensure_ascii=False), encoding="utf-8")  # fmt: skip
    post = s["year"].to_numpy() > config.BASE_YEAR
    card(ck, {
        "datum": datetime.now().isoformat(timespec="seconds"), "gruppierung": ck,
        "vektoren": CLUST[ck][0], "verfahren": CLUST[ck][1], "fragen": s.height,
        "themen": len(ids), "ausreisser": round(float(np.mean(labels == -1)), 4),
        "ausreisser_2015_2022": round(float(np.mean(labels[~post] == -1)), 4),
        "ausreisser_2023_2026": round(float(np.mean(labels[post] == -1)), 4),
        "labels_hash": hashlib.sha256(labels.astype(np.int64).tobytes()).hexdigest()[:12],
        **extra,
    })  # fmt: skip


def fit_bertopic(ck: str) -> None:
    from bertopic import BERTopic  # noqa: PLC0415
    from bertopic.representation import KeyBERTInspired  # noqa: PLC0415
    from hdbscan import HDBSCAN  # noqa: PLC0415
    from sklearn.feature_extraction.text import CountVectorizer  # noqa: PLC0415
    from umap import UMAP  # noqa: PLC0415

    key = CLUST[ck][0]
    s = sample()
    # Themen aus den Vektoren; Schlüsselwörter (c-TF-IDF) immer aus den Titeln wie D37 (D43 (3))
    docs, e = s["title"].to_list(), load_emb(key)
    mcs = max(10, round(MCS_SHARE * len(docs)))
    t0 = time.perf_counter()
    np.random.seed(config.SEED)
    model = BERTopic(
        embedding_model=st_model(key),
        umap_model=UMAP(n_neighbors=15, n_components=5, min_dist=0.0, metric="cosine",
                        random_state=config.SEED, low_memory=True),
        hdbscan_model=HDBSCAN(min_cluster_size=mcs, min_samples=MIN_SAMPLES, metric="euclidean",
                              cluster_selection_method="eom", core_dist_n_jobs=-1),
        vectorizer_model=CountVectorizer(**vectorizer_kwargs()),
        representation_model=KeyBERTInspired(),
        top_n_words=N_KEYWORDS, calculate_probabilities=False, low_memory=True,
    )  # fmt: skip
    topics, _ = model.fit_transform(docs, e)
    labels = np.asarray(topics, dtype=np.int64)
    kws = {k: [w for w, _ in model.get_topic(k)][:N_KEYWORDS]
           for k in sorted(set(labels.tolist()) - {-1})}  # fmt: skip
    save_labels(ck, s, labels, kws, {
        "seed": config.SEED, "min_cluster_size": mcs, "min_samples": MIN_SAMPLES,
        "umap": "n_neighbors=15, n_components=5, min_dist=0, cosine", "hdbscan": "eom",
        "pakete": {p: version(p) for p in ("bertopic", "umap-learn", "hdbscan", "torch")},
        "laufzeit_s": round(time.perf_counter() - t0, 1),
    })  # fmt: skip


def centroids(e: np.ndarray, labels: np.ndarray, ids: list[int]) -> np.ndarray:
    x = e / np.linalg.norm(e, axis=1, keepdims=True)
    c = np.stack([x[labels == k].mean(axis=0) for k in ids])
    return c / np.linalg.norm(c, axis=1, keepdims=True)


def fit_zuordnung(ck: str) -> None:
    """Gegenprobe wie D19/D37: Ausreißer dem Thema mit dem ähnlichsten Mittelpunkt zuordnen."""
    s = sample()
    base = pl.read_parquet(labels_path("qwen_text-bt"))["topic_id"].to_numpy().copy()
    e = load_emb("qwen_text")
    ids = sorted(set(base.tolist()) - {-1})
    c = centroids(e, base, ids)
    out = np.flatnonzero(base == -1)
    x = e[out] / np.linalg.norm(e[out], axis=1, keepdims=True)
    labels = base.copy()
    labels[out] = np.asarray(ids)[np.argmax(x @ c.T, axis=1)]
    kws = {
        int(k): v["keywords"]
        for k, v in json.loads(keywords_path("qwen_text-bt").read_text(encoding="utf-8")).items()
    }
    save_labels(ck, s, labels, kws, {"zugeordnet": int(len(out)), "basis": "qwen_text-bt"})


def fit_fastopic(ck: str) -> None:
    import torch  # noqa: PLC0415
    from fastopic import FASTopic  # noqa: PLC0415
    from topmost.preprocess import Preprocess  # noqa: PLC0415

    class _Preset:  # Vektoren werden vorgegeben
        def encode(self, *a, **k):
            raise RuntimeError("FASTopic soll die vorgegebenen Vektoren nutzen")

    s = sample()
    k = json.loads((RES / "modell_qwen_text-bt.json").read_text(encoding="utf-8"))["themen"]
    e = load_emb("qwen_text")
    np.random.seed(config.SEED)
    torch.manual_seed(config.SEED)
    t0 = time.perf_counter()
    device = config.FASTOPIC_DEVICE or torch_device()
    model = FASTopic(k, preprocess=Preprocess(vocab_size=config.FASTOPIC_VOCAB),
                     doc_embed_model=_Preset(), device=device, low_memory=True,
                     low_memory_batch_size=config.FASTOPIC_BATCH, num_top_words=N_KEYWORDS,
                     verbose=False)  # fmt: skip
    epochs = 5 if PROBE else config.FASTOPIC_EPOCHS
    _top, theta = model.fit_transform(s["text"].to_list(), epochs=epochs, preset_doc_embeddings=e)
    theta = theta.detach().cpu().numpy() if hasattr(theta, "detach") else np.asarray(theta)
    labels = theta.argmax(axis=1).astype(np.int64)
    kws = {i: w.split() for i, w in enumerate(model.get_top_words(N_KEYWORDS))}
    save_labels(ck, s, labels, kws, {
        "themen_vorgabe": k, "epochen": epochs, "batch": config.FASTOPIC_BATCH,
        "vokabular": config.FASTOPIC_VOCAB, "geraet": device, "seed": config.SEED,
        "pakete": {p: version(p) for p in ("fastopic", "topmost", "torch")},
        "laufzeit_s": round(time.perf_counter() - t0, 1),
    })  # fmt: skip


def fit() -> None:
    for ck, (_key, how) in CLUST.items():
        if labels_path(ck).exists():
            continue
        log(f"fit {ck} ...")
        {"bertopic": fit_bertopic, "zuordnung": fit_zuordnung, "fastopic": fit_fastopic}[how](ck)
        m = json.loads((RES / f"modell_{ck}.json").read_text(encoding="utf-8"))
        log(f"fit {ck}: {m['themen']} Themen, Ausreißer {m['ausreisser']:.1%}, "
            f"{m.get('laufzeit_s', 0) / 60:.1f} min")  # fmt: skip


# ----------------------------------------------------------------------------- Ziehungen
def _norm(t: str) -> str:
    return " ".join(t.lower().split())


def draws_path(ck: str) -> Path:
    return INT / f"ziehung_{ck}.json"


def sheets() -> None:
    """Je Thema 5 typische Fragen (am nächsten am Mittelpunkt), 10 zufällige Fragen zum Benennen
    und 10 davon getrennte zufällige Prüffragen; nie eine der 400 Prüffragen, keine doppelten
    Titel. Die Zuordnungs-Variante übernimmt typische und Benennungsfragen von ihren Kernen."""
    s = sample()
    titles, qids = s["title"].to_list(), s["question_id"].to_numpy()
    is_eval = s["eval"].to_numpy()
    for i, ck in enumerate(CLUST):
        if draws_path(ck).exists():
            continue
        labels = pl.read_parquet(labels_path(ck))["topic_id"].to_numpy()
        rng = np.random.default_rng(SEED + 10 + i)
        base = json.loads(draws_path(base_of(ck)).read_text()) if base_of(ck) != ck else None
        e = load_emb(CLUST[ck][0]) if base is None else None
        ids = sorted(set(labels.tolist()) - {-1})
        c = centroids(e, labels, ids) if base is None else None
        out = {}
        for j, k in enumerate(ids):
            idx = np.flatnonzero((labels == k) & ~is_eval)
            if base is None:
                x = e[idx] / np.linalg.norm(e[idx], axis=1, keepdims=True)
                order = idx[np.argsort(-(x @ c[j]), kind="stable")]
                typical, seen = [], set()
                for r in order:
                    if _norm(titles[r]) not in seen and len(typical) < N_TYPICAL:
                        typical.append(int(r))
                        seen.add(_norm(titles[r]))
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
            out[str(k)] = {"typisch": typical, "benennen": naming, "pruefen": check}
        draws_path(ck).write_text(json.dumps(out), encoding="utf-8")
        # zufällige Themen für die Prüfung nach D27 (für die Zuordnung dieselben wie ihre Kerne)
        tb = sorted(set(pl.read_parquet(labels_path(base_of(ck)))["topic_id"].to_list()) - {-1})
        rng_t = np.random.default_rng(SEED + 20 + list(CLUST).index(base_of(ck)))
        pick = sorted(rng_t.choice(tb, size=min(EVAL_TOPICS, len(tb)), replace=False).tolist())
        (INT / f"pruefthemen_{ck}.json").write_text(json.dumps(pick), encoding="utf-8")
        log(f"sheets {ck}: {len(ids)} Themen, Prüfthemen {len(pick)}")
    del qids


# ----------------------------------------------------------------------------- Benennen
def topics_to_name(ck: str) -> list[int]:
    """Alle Themen (der Wahltest braucht auch die Namen der Nachbarthemen); Probe: Themen der
    Prüffragen und Prüfthemen, höchstens 6."""
    ids = sorted(int(k) for k in json.loads(keywords_path(base_of(ck)).read_text("utf-8")))
    if not PROBE:
        return ids
    s = sample()
    lab = pl.read_parquet(labels_path(ck)).with_columns(eval=s["eval"])
    ev = set(lab.filter(pl.col("eval") & (pl.col("topic_id") >= 0))["topic_id"].to_list())
    pick = set(json.loads((INT / f"pruefthemen_{ck}.json").read_text()))
    return sorted(ev | pick)[:6]


def naming_items(ck: str, ver: str, ids: list[int]) -> list[tuple[str, str]]:
    s = sample()
    titles, bodies = s["title"].to_list(), s["body_text"].to_list()
    d = json.loads(draws_path(base_of(ck)).read_text())
    kws = json.loads(keywords_path(base_of(ck)).read_text(encoding="utf-8"))
    items = []
    for k in ids:
        kw = ", ".join(kws[str(k)]["keywords"])
        if ver == "v1":
            ts = [titles[r] for r in d[str(k)]["typisch"]]
            txt = f"Keywords: {kw}\nTypical titles:\n" + "\n".join(
                f"{i}. {t}" for i, t in enumerate(ts, 1)
            )
        else:
            rows = d[str(k)]["typisch"] + d[str(k)]["benennen"]
            parts = []
            for i, r in enumerate(rows, 1):
                b = body_excerpt(bodies[r], config.D43_NAME_BODY_CHARS)
                parts.append(f"Question {i}: {titles[r]}" + (f"\n{b}" if b else ""))
            txt = f"Keywords: {kw}\n\n" + "\n\n".join(parts)
        items.append((str(k), txt))
    return items


def name_task(ck: str, ver: str) -> str:
    return f"tf3v-namen-{base_of(ck)}-{ver}"


def namen() -> None:
    digest = model_digests().get(config.LLM_MODELS[NAMER], "unbekannt")
    done = set()
    for kand, (ck, ver) in KAND.items():
        ids = topics_to_name(ck)
        task = name_task(ck, ver)
        log(f"namen {kand}: {len(ids)} Themen ({task})")
        run_task(task, NAMER, naming_items(ck, ver, ids), NAME_PROMPT[ver], [], digest=digest,
                 call=name_one, progress=(task not in done))  # fmt: skip
        done.add(task)


def names(ck: str, ver: str) -> dict[int, str]:
    path = config.LLM_DIR / f"{name_task(ck, ver)}_{NAMER}.jsonl"
    out = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        if r["kategorie"]:
            out[int(r["id"])] = r["kategorie"]
    return out


# ----------------------------------------------------------------------------- Prüfen
def check_text(name: str, title: str, body: str | None) -> str:
    b = body_excerpt(body, config.D43_BODY_CHARS)
    return f"Topic name: {name}\nQuestion title: {title}" + (
        f"\nQuestion text (start): {b}" if b else ""
    )


def check_items(kand: str) -> pl.DataFrame:
    """Prüffragen eines Kandidaten: die 400 Prüffragen (mit Thema) und je Prüfthema 10 Fragen.
    Spalten: id, art, topic, question_id, name, text (text = None bei Namen „unclear“)."""
    ck, ver = KAND[kand]
    s = sample()
    titles, bodies = s["title"].to_list(), s["body_text"].to_list()
    qids = s["question_id"].to_numpy()
    labels = pl.read_parquet(labels_path(ck))["topic_id"].to_numpy()
    nm = names(ck, ver)
    rows = []
    for r in np.flatnonzero(s["eval"].to_numpy()):
        k = int(labels[r])
        if k >= 0:
            rows.append(("q", k, int(r)))
    d = json.loads(draws_path(ck).read_text())
    pick = json.loads((INT / f"pruefthemen_{ck}.json").read_text())
    for k in pick:
        rows += [("t", int(k), int(r)) for r in d[str(k)]["pruefen"]]
    out = []
    for art, k, r in rows:
        name = nm.get(k)
        ok = name is not None and name.strip().lower() != UNCLEAR
        out.append({
            "id": f"q{qids[r]}" if art == "q" else f"t{k}_{qids[r]}", "art": art, "topic": k,
            "question_id": int(qids[r]), "name": name,
            "text": check_text(name, titles[r], bodies[r]) if ok else None,
        })  # fmt: skip
    return pl.DataFrame(out, schema={"id": pl.String, "art": pl.String, "topic": pl.Int64,
                                     "question_id": pl.Int64, "name": pl.String,
                                     "text": pl.String})  # fmt: skip


def check_task(kand: str) -> str:
    ck, ver = KAND[kand]
    return f"tf3v-check-{base_of(ck)}-{ver}"


def check() -> None:
    digests = model_digests()
    for key in CHECKERS:  # je Modell alle Kandidaten nacheinander (Modell bleibt geladen)
        for kand in KAND:
            it = check_items(kand).filter(pl.col("text").is_not_null())
            items = list(zip(it["id"], it["text"], strict=True))
            if PROBE:
                items = items[:8]
            log(f"check {kand}/{key}: {len(items)} Einträge ({check_task(kand)})")
            run_task(check_task(kand), key, items, CHECK_PROMPT, ("yes", "no"),
                     digest=digests.get(config.LLM_MODELS[key], "unbekannt"))  # fmt: skip


def answers(kand: str, key: str, task: str | None = None, prompt: str = CHECK_PROMPT):
    path = config.LLM_DIR / f"{task or check_task(kand)}_{key}.jsonl"
    rows = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            if r["prompt"] == prompt:
                rows[r["id"]] = r["kategorie"]
    return pl.DataFrame({"id": list(rows), key: list(rows.values())},
                        schema={"id": pl.String, key: pl.String})  # fmt: skip


# ----------------------------------------------------------------------------- Wahltest
LETTERS = "ABCDE"


def choice_items(kand: str) -> pl.DataFrame:
    """Je Prüffrage mit benanntem Thema: eigenes Thema + die 4 ähnlichsten benannten Themen
    (Kosinus der Mittelpunkte der Kerne), Reihenfolge zufällig je Frage (Seed + Frage-ID)."""
    ck, ver = KAND[kand]
    s = sample()
    titles, bodies = s["title"].to_list(), s["body_text"].to_list()
    qids = s["question_id"].to_numpy()
    labels = pl.read_parquet(labels_path(ck))["topic_id"].to_numpy()
    core = pl.read_parquet(labels_path(base_of(ck)))["topic_id"].to_numpy()
    nm = names(ck, ver)
    ok = {k for k, v in nm.items() if v.strip().lower() != UNCLEAR}
    ids = sorted(set(core.tolist()) - {-1})
    c = centroids(load_emb(CLUST[base_of(ck)][0]), core, ids)
    sim = c @ c.T
    pos = {k: i for i, k in enumerate(ids)}
    out = []
    for r in np.flatnonzero(s["eval"].to_numpy()):
        k = int(labels[r])
        if k not in ok:
            continue
        order = [ids[j] for j in np.argsort(-sim[pos[k]], kind="stable") if ids[j] != k]
        nbrs = [j for j in order if j in ok][: config.D43_CHOICE_OPTIONS - 1]
        opts = [k, *nbrs]
        perm = np.random.default_rng(SEED + 30 + int(qids[r])).permutation(len(opts))
        opts = [opts[i] for i in perm]
        b = body_excerpt(bodies[r], config.D43_BODY_CHARS)
        txt = (
            f"Question title: {titles[r]}"
            + (f"\nQuestion text (start): {b}" if b else "")
            + "\n\nTopics:\n"
            + "\n".join(f"{LETTERS[i]}. {nm[o]}" for i, o in enumerate(opts))
        )
        out.append({"id": f"w{qids[r]}_{k}", "question_id": int(qids[r]), "topic": k,
                    "richtig": LETTERS[opts.index(k)], "text": txt})  # fmt: skip
    return pl.DataFrame(out, schema={"id": pl.String, "question_id": pl.Int64, "topic": pl.Int64,
                                     "richtig": pl.String, "text": pl.String})  # fmt: skip


def choice_task(kand: str) -> str:
    ck, ver = KAND[kand]
    return f"tf3v-wahl-{base_of(ck)}-{ver}"


CHOICE_MODEL = "phi"  # unabhängig vom benennenden Modell (Qwen)


def wahl() -> None:
    digest = model_digests().get(config.LLM_MODELS[CHOICE_MODEL], "unbekannt")
    for kand in KAND:
        it = choice_items(kand)
        items = list(zip(it["id"], it["text"], strict=True))[: 8 if PROBE else None]
        log(f"wahl {kand}: {len(items)} Fragen ({choice_task(kand)})")
        run_task(choice_task(kand), CHOICE_MODEL, items, "themen_wahl", tuple(LETTERS),
                 digest=digest)  # fmt: skip


# ----------------------------------------------------------------------------- Auswertung
def evaluate() -> None:
    s = sample()
    res, details = [], []
    for kand, (ck, ver) in KAND.items():
        it = check_items(kand)
        for key in CHECKERS:
            it = it.join(answers(kand, key), on="id", how="left")
        a, b = CHECKERS
        it = it.with_columns(fit_a=pl.col(a) == "yes", fit_b=pl.col(b) == "yes")
        it = it.with_columns(
            pl.when(pl.col("text").is_null()).then(False).otherwise(pl.col(c)).alias(c)
            for c in ("fit_a", "fit_b")
        )  # „unclear“ = passt nicht
        labels = pl.read_parquet(labels_path(ck)).with_columns(eval=s["eval"])
        ev = labels.filter("eval").select("question_id", "topic_id")
        q = ev.join(
            it.filter(pl.col("art") == "q").select("question_id", "fit_a", "fit_b"),
            on="question_id",
            how="left",
        ).with_columns(has_topic=pl.col("topic_id") >= 0)
        cs = correct_share(q)
        tp = topic_pass(it.filter(pl.col("art") == "t").select("topic", "fit_a", "fit_b"))
        both = it.filter(pl.col("text").is_not_null() & pl.col(a).is_not_null()
                         & pl.col(b).is_not_null())  # fmt: skip
        kap = kappa_ci(both[a].to_list(), both[b].to_list(), ["yes", "no"]) if both.height else {}
        m = json.loads((RES / f"modell_{ck}.json").read_text(encoding="utf-8"))
        nm = names(ck, ver)
        named = topics_to_name(ck)
        ch = choice_items(kand).join(
            answers(kand, CHOICE_MODEL, choice_task(kand), "themen_wahl"), on="id", how="left"
        )
        n_topic = int(q["has_topic"].sum())  # Fragen mit Thema; ohne Antwort/„unclear“ = falsch
        wahl_ok = int((ch[CHOICE_MODEL] == ch["richtig"]).fill_null(False).sum())
        post = q.join(s.select("question_id", "year"), on="question_id")
        post = post.filter(pl.col("year") > config.BASE_YEAR)
        res.append({
            "kandidat": kand, "gruppierung": ck, "vektoren": CLUST[ck][0],
            "verfahren": CLUST[ck][1], "benennung": ver, "themen": m["themen"],
            "ausreisser": m["ausreisser"], **{k: cs[k] for k in (
                "n", "richtig", "anteil_richtig", "ci_low", "ci_high", "abdeckung",
                "passung_mit_thema", "passt_a_mit_thema", "passt_b_mit_thema")},
            "pruefthemen": tp.height, "bestanden": int(tp["bestanden"].sum()),
            "anteil_bestanden": float(tp["bestanden"].mean()) if tp.height else float("nan"),
            "wahl_mit_thema": wahl_ok / n_topic if n_topic else float("nan"),
            "namen_eindeutig": unique_name_share([nm[k] for k in named if k in nm]),
            "unclear": sum(nm.get(k, "").strip().lower() == UNCLEAR for k in named),
            "kappa": kap.get("kappa"), "n_2023_2026": post.height,
            "richtig_2023_2026": int((post["topic_id"].ge(0) & post["fit_a"].fill_null(False)
                                      & post["fit_b"].fill_null(False)).sum()),
            "laufzeit_min": round(m.get("laufzeit_s", 0) / 60, 1),
        })  # fmt: skip
        details.append(it.with_columns(kandidat=pl.lit(kand)).drop("text"))
    tab = pl.DataFrame(res)
    OUT.mkdir(parents=True, exist_ok=True)
    pl.concat(details).write_parquet(OUT / "pruefung_details.parquet")
    tab.write_csv(RES / "vergleich.csv")
    win = pick_winner(tab)
    (RES / "auswahl.json").write_text(json.dumps({
        "datum": datetime.now().isoformat(timespec="seconds"), "sieger": win,
        "regel": "wählbar nur mit Trennschärfe höchstens 10 Prozentpunkte unter der besten; "
                 "dann höchster Anteil richtig eingeordneter Prüffragen; Abstand < 3 "
                 "Prozentpunkte → mehr bestandene Prüfthemen → kleinere Nummer (D43)",
        "kandidat": tab.filter(pl.col("kandidat") == win).to_dicts()[0],
    }, ensure_ascii=False, indent=2), encoding="utf-8")  # fmt: skip
    write_report(tab, win)
    log(f"eval: Sieger {win}")


def _p(x) -> str:
    # + 1e-9: ,5 wird aufgerundet (0,7525 ist als Gleitkommazahl knapp kleiner)
    return "–" if x is None or x != x else f"{100 * x + 1e-9:.1f}".replace(".", ",") + " %"


def _k(x) -> str:
    return "–" if x is None else f"{x:.2f}".replace(".", ",")


def write_report(tab: pl.DataFrame, win: str) -> None:
    s = sample()
    lines = [
        "# TF3 Modellvergleich (AP25, D43 Teil A)",
        "",
        f"Erzeugt {datetime.now():%d.%m.%Y %H:%M}. Stichprobe: "
        + f"{s.height:,}".replace(",", ".")
        + " zufällige klassische "
        f"Fragen 2015–2026; dieselben {EVAL_N} Prüffragen für alle Kandidaten; je Kandidat "
        f"{EVAL_TOPICS} zufällige Themen mit 10 Prüffragen. Prüfung: Qwen3.5-9B und Phi-4 "
        f"unabhängig, Prompt `{CHECK_PROMPT}`. **Modellurteile, keine menschliche Prüfung.**",
        "",
        "„Richtig eingeordnet“ = Frage hat ein Thema, und beide Modelle sagen, dass sie zum Namen "
        "passt. Fragen ohne Thema zählen als nicht richtig eingeordnet. Trennschärfe = Anteil der "
        "Fragen mit Thema, bei denen Phi-4 unter dem eigenen und den 4 ähnlichsten Themen das "
        "eigene wählt (Prompt `themen_wahl`).",
        "",
        "| Kandidat | Vektoren | Verfahren | Namen | Themen | ohne Thema | richtig eingeordnet "
        "[95 %-KI] | Passung mit Thema | Trennschärfe (Wahl aus 5) | Prüfthemen bestanden | "
        "eindeutige Namen | κ Qwen/Phi | unclear |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in tab.iter_rows(named=True):
        star = " **(Sieger)**" if r["kandidat"] == win else ""
        lines.append(
            f"| {r['kandidat']}{star} | {r['vektoren']} | {r['verfahren']} | {r['benennung']} | "
            f"{r['themen']} | {_p(r['ausreisser'])} | {_p(r['anteil_richtig'])} "
            f"[{_p(r['ci_low'])}; {_p(r['ci_high'])}] | {_p(r['passung_mit_thema'])} | "
            f"{_p(r['wahl_mit_thema'])} | {r['bestanden']}/{r['pruefthemen']} | "
            f"{_p(r['namen_eindeutig'])} | "
            f"{_k(r['kappa'])} | "
            f"{r['unclear']} |"
        )  # fmt: skip
    regel = json.loads((RES / "auswahl.json").read_text(encoding="utf-8"))["regel"]
    lines += ["", f"Auswahlregel (D43): {regel}.", f"**Sieger: {win}.**", ""]
    v1 = RES / "pruefung_nur_titel.csv"
    if v1.exists():  # Nachtrag D43: nur berichtet
        lines += [
            "## Zusatzprüfung nur am Titel (Nachtrag D43, nur berichtet)", "",
            "Dieselben Prüffragen, alter Prompt `themen_check` v1, die Modelle sehen nur Namen "
            "und Titel (wie D37). Trennt den Effekt der Prüfung mit Textanfang vom Effekt des "
            "Verfahrens.", "",
            "| Kandidat | richtig eingeordnet [95 %-KI] | Passung mit Thema | Qwen | Phi-4 | "
            "Prüfthemen bestanden |", "|---|---|---|---|---|---|",
        ]  # fmt: skip
        for r in pl.read_csv(v1).iter_rows(named=True):
            lines.append(f"| {r['kandidat']} | {_p(r['anteil_richtig'])} [{_p(r['ci_low'])}; "
                         f"{_p(r['ci_high'])}] | {_p(r['passung_mit_thema'])} | "
                         f"{_p(r['passt_a_mit_thema'])} | {_p(r['passt_b_mit_thema'])} | "
                         f"{r['bestanden']}/{r['pruefthemen']} |")  # fmt: skip
        lines.append("")
    RES.mkdir(parents=True, exist_ok=True)
    (RES / "bericht.md").write_text("\n".join(lines), encoding="utf-8")


def check_v1() -> None:
    """Nur berichtet (D43, Nachtrag): K1 und der Sieger zusätzlich mit dem alten Prüfprompt
    `themen_check` v1 (nur Name + Titel, wie D37). Trennt, wie viel der Verbesserung daher kommt,
    dass die Prüfung v2 auch den Anfang des Fragetexts zeigt. Ändert die Auswahl nicht."""
    win = json.loads((RES / "auswahl.json").read_text(encoding="utf-8"))["sieger"]
    digests = model_digests()
    s = sample()
    title = dict(zip(s["question_id"].to_list(), s["title"].to_list(), strict=True))
    out = []
    for kand in dict.fromkeys(["K1", win]):
        it = check_items(kand).filter(pl.col("text").is_not_null())
        tt = pl.col("question_id").replace_strict(title, return_dtype=pl.String)
        it = it.with_columns(text=pl.format("Topic name: {}\nQuestion title: {}", "name", tt))
        task = f"tf3v-checkv1-{check_task(kand)[11:]}"
        for key in CHECKERS:
            log(f"check-v1 {kand}/{key}: {it.height} Einträge ({task})")
            dg = digests.get(config.LLM_MODELS[key], "unbekannt")
            items = list(zip(it["id"], it["text"], strict=True))[: 8 if PROBE else None]
            run_task(task, key, items, "themen_check", ("yes", "no"), digest=dg)
        # Auswertung wie evaluate(), nur mit den v1-Antworten
        it = check_items(kand)
        for key in CHECKERS:
            it = it.join(answers(kand, key, task, "themen_check"), on="id", how="left")
        a, b = CHECKERS
        it = it.with_columns(
            fit_a=pl.when(pl.col("text").is_null()).then(False).otherwise(pl.col(a) == "yes"),
            fit_b=pl.when(pl.col("text").is_null()).then(False).otherwise(pl.col(b) == "yes"),
        )
        ck = KAND[kand][0]
        labels = pl.read_parquet(labels_path(ck)).with_columns(eval=s["eval"])
        q = (labels.filter("eval").select("question_id", "topic_id")
             .join(it.filter(pl.col("art") == "q").select("question_id", "fit_a", "fit_b"),
                   on="question_id", how="left")
             .with_columns(has_topic=pl.col("topic_id") >= 0))  # fmt: skip
        tp = topic_pass(it.filter(pl.col("art") == "t").select("topic", "fit_a", "fit_b"))
        out.append({"kandidat": kand, "pruefprompt": "themen_check v1 (nur Titel)",
                    **correct_share(q), "bestanden": int(tp["bestanden"].sum()),
                    "pruefthemen": tp.height})  # fmt: skip
    pl.DataFrame(out).write_csv(RES / "pruefung_nur_titel.csv")
    log("check-v1: results/tf3_vergleich/pruefung_nur_titel.csv")


def ki_thema(fassung: str = "v3") -> None:
    """Kalibrierung vor AP26 (D43 Teil B): Prompt ki_thema_<fassung> an den Themen von K4/K8
    (gleiche Namen), Eingabe wie im Hauptlauf (Name, Schlüsselwörter, 5 typische Titel).
    v2 = Entwurf, v3 = nach der Kalibrierung geschärft (einmal)."""
    prompt = f"ki_thema_{fassung}"
    ck = "qwen_text-bt"
    s = sample()
    titles = s["title"].to_list()
    d = json.loads(draws_path(ck).read_text())
    kws = json.loads(keywords_path(ck).read_text(encoding="utf-8"))
    nm = names(ck, "v2")
    items = []
    for k, r in d.items():
        name = nm.get(int(k))
        if name is None or name.strip().lower() == UNCLEAR:
            continue
        typ = "\n".join(f"{i}. {titles[j]}" for i, j in enumerate(r["typisch"], 1))
        kw = ", ".join(kws[k]["keywords"])
        items.append((k, f"Topic name: {name}\nKeywords: {kw}\nTypical titles:\n{typ}"))
    items = items[: 8 if PROBE else None]
    digests = model_digests()
    cats = ("genai", "ml", "none")
    for key in CHECKERS:
        log(f"ki-thema {fassung} {key}: {len(items)} Themen")
        run_task(f"tf3v-kithema-{ck}-v2", key, items, prompt, cats,
                 digest=digests.get(config.LLM_MODELS[key], "unbekannt"))  # fmt: skip
    a, b = (answers("K4", key, f"tf3v-kithema-{ck}-v2", prompt) for key in CHECKERS)
    t = a.join(b, on="id", how="full", coalesce=True).with_columns(
        name=pl.col("id").cast(pl.Int64).replace_strict(nm, default=None),
        groesse=pl.col("id").map_elements(lambda k: kws[k]["size"], return_dtype=pl.Int64),
    )
    t.write_csv(RES / f"ki_thema_kalibrierung_{fassung}.csv")
    both = t.drop_nulls(list(CHECKERS))
    kap = kappa_ci(both[CHECKERS[0]].to_list(), both[CHECKERS[1]].to_list(), list(cats))
    log(f"ki-thema {fassung}: κ = {kap['kappa']:.2f}; " + ", ".join(
        f"{c}: Qwen {int((t[CHECKERS[0]] == c).sum())}, Phi {int((t[CHECKERS[1]] == c).sum())}"
        for c in cats))  # fmt: skip


STEPS = {"stichprobe": sample, "embed": embed, "fit": fit, "sheets": sheets, "namen": namen,
         "check": check, "wahl": wahl, "eval": evaluate}  # fmt: skip


def report_only() -> None:
    """Bericht aus vergleich.csv und auswahl.json neu schreiben, ohne neu auszuwerten."""
    win = json.loads((RES / "auswahl.json").read_text(encoding="utf-8"))["sieger"]
    write_report(pl.read_csv(RES / "vergleich.csv"), win)


EXTRA = {
    "check-v1": check_v1,
    "ki-thema": ki_thema,
    "bericht": report_only,
}  # nur ausdrücklich aufgerufen, nicht in „all“


def main() -> None:
    step = sys.argv[1] if len(sys.argv) > 1 else "all"
    if step in EXTRA:
        EXTRA[step](*sys.argv[2:])
        return
    for name, fn in STEPS.items():
        if step in (name, "all"):
            t0 = time.perf_counter()
            fn()
            log(f"Schritt {name} fertig ({(time.perf_counter() - t0) / 60:.1f} min)")


if __name__ == "__main__":
    main()
