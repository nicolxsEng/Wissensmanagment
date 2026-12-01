"""D36: Beide Text-Klassifikatoren auf ALLE klassischen Fragen 2015–2026 (Vollerhebung).

Bisher (AP10, D35) wurden 2.000 zufällige Fragen je Jahr eingeordnet und auf alle Fragen
hochgerechnet. Hier ordnen dieselben Endmodelle (gleiche Daten, gleicher Seed, gleicher Code)
jede klassische Frage ein. Die Stichprobenergebnisse bleiben unverändert bestehen.

uv run python scripts/19_text_all.py train     # beide Endmodelle trainieren und speichern (~1 h)
uv run python scripts/19_text_all.py check     # Wiedergabe: gleiche Labels wie in der Stichprobe?
uv run python scripts/19_text_all.py predict   # alle Fragen, jahresweise, setzt nach Abbruch fort
uv run python scripts/19_text_all.py shares    # Anzahlen und Anteile je Jahr
uv run python scripts/19_text_all.py report    # results/classify_all/bericht.md

Ausgaben: data/interim/models/{ap10,d35}/, data/interim/classified_all/<modell>_<jahr>.parquet,
data/processed/text_counts_all.csv, results/classify_all/.
"""

import importlib.util
import json
import sys
import time
from datetime import datetime

import numpy as np
import polars as pl

from sov import config
from sov.classify.data import model_input
from sov.io import load_questions, load_texts

P = config.PROCESSED_DIR
MODELS = config.INTERIM_DIR / "models"
PRED = config.INTERIM_DIR / "classified_all"
OUT = config.RESULTS_DIR / "classify_all"
CATS = list(config.QUESTION_CATEGORIES)
YEARS = [y for y in config.YEARS if y >= config.TREND_START]
CHUNK = 5_000


def _script(name: str):
    spec = importlib.util.spec_from_file_location(name, config.PROJECT_ROOT / "scripts" / name)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _spec() -> dict:
    """Welche Endmodelle: genau die Gewinner aus AP10 und D35, unverändert."""
    ap10 = json.loads((config.RESULTS_DIR / "classify" / "modell.json").read_text())
    d35 = json.loads((config.RESULTS_DIR / "classify_tags" / "modell.json").read_text())
    return {
        "ap10": {"verfahren": ap10["verfahren"], "mit_tags": False,
                 "konfusion": config.RESULTS_DIR / "classify" / "konfusion.json",
                 "stichprobe": P / "classified_sample.parquet"},
        "d35": {"verfahren": d35["verfahren"], "mit_tags": d35["mit_tags"],
                "konfusion": config.RESULTS_DIR / "classify_tags" / "konfusion.json",
                "stichprobe": P / "classified_sample_tags.parquet"},
    }  # fmt: skip


# ----------------------------------------------------------------------------- train
def train() -> None:
    """Endmodelle exakt wie in `apply` von AP10 bzw. D35 (gleiche Funktionen), dann speichern."""
    spec = _spec()
    m10 = _script("10_classify.py")
    tr_x, tr_y = m10.load_labeled("train")
    te_x, te_y = m10.load_labeled("test")
    best_c = float(json.loads((m10.OUT / "auswahl.json").read_text())["tfidf_logreg"].split("=")[1])
    model = m10.candidates(best_c)[spec["ap10"]["verfahren"]]().fit(tr_x + te_x, tr_y + te_y)
    model.model.save_pretrained(str(MODELS / "ap10"))
    print(f"ap10 gespeichert ({len(tr_x) + len(te_x)} Trainingsfragen)")

    m18 = _script("18_text_tags.py")
    make, tags = m18.candidates(m18._best_c())[spec["d35"]["verfahren"]]
    tr_x, tr_y = m18.load_labeled("train", tags)
    te_x, te_y = m18.load_labeled("test", tags)
    model = make().fit(tr_x + te_x, tr_y + te_y)
    model.model.save_pretrained(str(MODELS / "d35"))
    print(f"d35 gespeichert ({len(tr_x) + len(te_x)} Trainingsfragen)")


def _load(key: str):
    from setfit import SetFitModel  # noqa: PLC0415

    from sov.classify.candidates import device  # noqa: PLC0415

    m = SetFitModel.from_pretrained(str(MODELS / key), device=device())
    m.model_body.max_seq_length = 256
    return m


# ----------------------------------------------------------------------------- check
def check() -> None:
    """Wiedergabe: Endmodelle neu trainiert → gleiche Labels auf der bisherigen Stichprobe?"""
    OUT.mkdir(parents=True, exist_ok=True)
    res = {}
    for key, s in _spec().items():
        old = pl.read_parquet(s["stichprobe"]).select("question_id", "label")
        src = P / ("classify_apply_inputs_tags.parquet" if s["mit_tags"]
                   else "classify_apply_inputs.parquet")  # fmt: skip
        df = pl.read_parquet(src).join(old, on="question_id")
        pred = [str(x) for x in _load(key).predict(df["text"].to_list(), batch_size=64)]
        same = float(np.mean(np.array(pred) == df["label"].to_numpy()))
        res[key] = {"n": df.height, "gleich": same}
        print(f"{key}: {same:.2%} gleiche Labels auf {df.height} Stichprobenfragen")
    (OUT / "wiedergabe.json").write_text(json.dumps(res, indent=2))


# ----------------------------------------------------------------------------- predict
def _inputs(year: int, tags: bool) -> pl.DataFrame:
    q = load_questions(["question_id", "year", "is_classic", "tags"])
    q = q.filter(pl.col("is_classic") & (pl.col("year") == year)).select(
        "question_id", "year", "tags"
    )
    t = (
        load_texts(["question_id", "title", "body_text", "body_code"])
        .filter(pl.col("question_id").is_in(q["question_id"].to_list()))
        .collect()
    )
    df = q.join(t, on="question_id", how="left")
    assert df["title"].null_count() == 0, f"Texte fehlen für {year}"
    if tags:
        from sov.classify.data import model_input_tags  # noqa: PLC0415

        texts = [model_input_tags(a, [] if g is None else list(g), b or "", c or "")
                 for a, g, b, c in zip(df["title"], df["tags"], df["body_text"],
                                       df["body_code"], strict=True)]  # fmt: skip
    else:
        texts = [model_input(a, b or "", c or "")
                 for a, b, c in zip(df["title"], df["body_text"], df["body_code"],
                                    strict=True)]  # fmt: skip
    return df.select("question_id", "year").with_columns(text=pl.Series(texts))


def predict() -> None:
    PRED.mkdir(parents=True, exist_ok=True)
    spec = _spec()
    models = {k: _load(k) for k in spec}
    for y in sorted(YEARS, reverse=True):  # kleine Jahre zuerst → früh erste Ergebnisse
        todo = [k for k in spec if not (PRED / f"{k}_{y}.parquet").exists()]
        if not todo:
            continue
        cache: dict[bool, pl.DataFrame] = {}
        for k in todo:
            tags = spec[k]["mit_tags"]
            if tags not in cache:
                cache[tags] = _inputs(y, tags)
            df = cache[tags]
            t0, preds = time.time(), []
            texts = df["text"].to_list()
            for i in range(0, len(texts), CHUNK):
                preds += [str(x) for x in models[k].predict(texts[i : i + CHUNK], batch_size=64)]
                done = min(i + CHUNK, len(texts))
                rate = done / (time.time() - t0)
                print(f"  {k} {y}: {done}/{len(texts)} ({rate:.0f}/s, "
                      f"Rest {(len(texts) - done) / rate / 60:.0f} min)", flush=True)  # fmt: skip
            out = df.select("question_id", "year").with_columns(
                label=pl.Series(preds), verfahren=pl.lit(spec[k]["verfahren"])
            )
            tmp = PRED / f"{k}_{y}.tmp.parquet"
            out.write_parquet(tmp)
            tmp.rename(PRED / f"{k}_{y}.parquet")  # erst nach vollständigem Jahr sichtbar
            print(f"{k} {y}: {df.height} Fragen fertig", flush=True)


# ----------------------------------------------------------------------------- shares
def _correct(obs: np.ndarray, conf: list[list[int]]) -> np.ndarray | None:
    c = np.asarray(conf, dtype=float)
    if not all(c[i, i] > 0 for i in range(len(c))):
        return None  # Korrektur nicht bestimmt (D35-Nachtrag)
    m = (c / c.sum(axis=1, keepdims=True)).T
    pi, *_ = np.linalg.lstsq(m, obs, rcond=None)
    pi = np.clip(pi, 0, 1)
    return pi / pi.sum()


def shares() -> None:
    rows = []
    for key, s in _spec().items():
        conf = json.loads(s["konfusion"].read_text())[s["verfahren"]]
        for y in YEARS:
            f = PRED / f"{key}_{y}.parquet"
            if not f.exists():
                continue
            d = pl.read_parquet(f)
            n = d.height
            obs = np.array([(d["label"] == lab).sum() / n for lab in CATS])
            adj = _correct(obs, conf)
            for i, lab in enumerate(CATS):
                rows.append({"messung": key, "year": y, "label": lab, "n_year": n,
                             "n": int((d["label"] == lab).sum()), "share": float(obs[i]),
                             "share_adjusted": None if adj is None else float(adj[i]),
                             "n_adjusted": None if adj is None else float(adj[i] * n)})  # fmt: skip
    pl.DataFrame(rows, schema_overrides={"share_adjusted": pl.Float64,
                                         "n_adjusted": pl.Float64}).write_csv(
        P / "text_counts_all.csv"
    )  # fmt: skip
    print(f"{len(rows)} Zeilen → text_counts_all.csv")


# ----------------------------------------------------------------------------- report
def report() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    d = pl.read_csv(P / "text_counts_all.csv")
    wd = (
        json.loads((OUT / "wiedergabe.json").read_text())
        if (OUT / "wiedergabe.json").exists()
        else {}
    )

    def de(x: float, k: int = 1) -> str:
        return f"{x:,.{k}f}".replace(",", " ").replace(".", ",").replace(" ", ".")

    lines = [
        "# Alle Fragen statt Stichprobe (D36)", "",
        f"Erzeugt: {datetime.now():%d.%m.%Y %H:%M}. Beide Text-Klassifikatoren (AP10: Referenz "
        "ohne Tags; D35: Referenz mit Tags) ordnen **jede** klassische Frage 2015–2026 ein. "
        "Die Stichprobenergebnisse (2.000 je Jahr) bleiben unverändert in "
        "`results/classify/` und `results/classify_tags/`.", "",
        "## Wiedergabe der Endmodelle", "",
        *[f"- {k}: {de(100 * v['gleich'])} % gleiche Labels wie im bisherigen Lauf "
          f"({v['n']} Stichprobenfragen)" for k, v in wd.items()],
        "",
        "## Fragen je Kategorie (gezählt, nicht hochgerechnet)", "",
        "| Jahr | alle | G AP10 | U AP10 | S AP10 | G D35 | U D35 | S D35 |",
        "|---|---|---|---|---|---|---|---|",
    ]  # fmt: skip
    for y in sorted(d["year"].unique().to_list()):
        s = d.filter(pl.col("year") == y)

        def cell(m: str, lab: str, s=s) -> str:
            r = s.filter((pl.col("messung") == m) & (pl.col("label") == lab))
            return f"{de(r['n'].item(), 0)} ({de(100 * r['share'].item())} %)" if r.height else "–"

        n = s["n_year"].max()
        lines.append(f"| {y} | {de(n, 0)} | " + " | ".join(cell(m, lab) for m in ("ap10", "d35")
                                                            for lab in CATS) + " |")  # fmt: skip
    if d.filter(pl.col("messung") == "ap10")["share_adjusted"].null_count() == 0:
        lines += ["", "## AP10 korrigiert nach Forman (2008), wie bisher", "",
                  "| Jahr | G | U | S |", "|---|---|---|---|"]  # fmt: skip
        for y in sorted(d["year"].unique().to_list()):
            s = d.filter((pl.col("year") == y) & (pl.col("messung") == "ap10"))
            if s.height:
                lines.append(f"| {y} | " + " | ".join(
                    f"{de(s.filter(pl.col('label') == lab)['n_adjusted'].item(), 0)}"
                    for lab in CATS) + " |")  # fmt: skip
    lines += ["", "D35: Korrektur nach Forman nicht bestimmt (keine S-Testfrage erkannt), "
              "daher nur gezählte Werte."]  # fmt: skip
    (OUT / "bericht.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    step = sys.argv[1] if len(sys.argv) > 1 else "train"
    {"train": train, "check": check, "predict": predict, "shares": shares,
     "report": report}[step]()  # fmt: skip
