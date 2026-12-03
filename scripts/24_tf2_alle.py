"""AP21: Alle klassischen Fragen 2015–2026 mit dem gewählten Endmodell einordnen (D39).

uv run python scripts/24_tf2_alle.py messen      # Laufzeit an 2.000 Fragen
uv run python scripts/24_tf2_alle.py alle        # jahresweise, setzt nach Abbruch fort
uv run python scripts/24_tf2_alle.py wiedergabe  # 10.000 Fragen ein zweites Mal: gleich?
uv run python scripts/24_tf2_alle.py pruefen     # Summe je Jahr = klassische Fragen je Jahr

Endmodell, Temperatur und Schwelle „unsicher“ aus AP20 (`results/tf2_mixed/auswahl.json`);
nie ein Modell, das die Prüfmenge gesehen hat. Eingabe wie im Panel (Titel, Tags, Text, Code).
Ausgaben: data/interim/tf2_mixed/alle/<jahr>.parquet (question_id, label, p_G, p_U, p_S,
unsicher), results/tf2_mixed/anwendung.json.
"""

import json
import os
import sys
import time
from datetime import datetime

os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")

import numpy as np  # noqa: E402
import polars as pl  # noqa: E402

from sov import config  # noqa: E402
from sov.classify.data import model_input_tags  # noqa: E402
from sov.classify.final import calibrate, load_final, selection  # noqa: E402
from sov.device import make_deterministic  # noqa: E402
from sov.io import load_questions, load_texts  # noqa: E402

OUT = config.TF2_DIR
ALLE = config.TF2_INTERIM / "alle"
STATE = OUT / "anwendung.json"
CATS = list(config.QUESTION_CATEGORIES)
YEARS = list(range(config.TREND_START, config.YEARS[-1] + 1))
CHUNK = 5_000
REPRO_N = 10_000


def _state(key: str, value: dict) -> None:
    s = json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {}
    s[key] = value
    STATE.write_text(json.dumps(s, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def inputs(year: int | None = None, ids: list[int] | None = None) -> pl.DataFrame:
    q = load_questions(["question_id", "year", "is_classic", "tags"])
    q = q.filter(pl.col("is_classic") & pl.col("year").is_between(YEARS[0], YEARS[-1]))
    if year is not None:
        q = q.filter(pl.col("year") == year)
    if ids is not None:
        q = q.filter(pl.col("question_id").is_in(ids))
    t = (load_texts(["question_id", "title", "body_text", "body_code"])
         .filter(pl.col("question_id").is_in(q["question_id"].to_list())).collect())  # fmt: skip
    df = q.join(t, on="question_id", how="left").sort("question_id")
    assert df["title"].null_count() == 0, "Texte fehlen"
    texts = [model_input_tags(a, [] if g is None else list(g), b or "", c or "")
             for a, g, b, c in zip(df["title"], df["tags"], df["body_text"], df["body_code"],
                                   strict=True)]  # fmt: skip
    return df.select("question_id", "year").with_columns(text=pl.Series(texts))


def _predict(model, cal: dict, texts: list[str], label: str = "") -> tuple[np.ndarray, np.ndarray]:
    probs, t0 = [], time.time()
    for i in range(0, len(texts), CHUNK):
        probs.append(model.predict_proba(texts[i : i + CHUNK]))
        done = min(i + CHUNK, len(texts))
        if label:
            rate = done / (time.time() - t0)
            print(f"  {label}: {done}/{len(texts)} ({rate:.0f}/s, Rest "
                  f"{(len(texts) - done) / rate / 60:.0f} min)", flush=True)  # fmt: skip
    return calibrate(np.vstack(probs), cal)


def _frame(df: pl.DataFrame, pc: np.ndarray, uns: np.ndarray) -> pl.DataFrame:
    return df.select("question_id", "year").with_columns(
        label=pl.Series([CATS[i] for i in pc.argmax(axis=1)]),
        **{f"p_{c}": pl.Series(pc[:, i].astype(np.float32)) for i, c in enumerate(CATS)},
        unsicher=pl.Series(uns),
    )


def _model():
    sel = selection()
    name = sel["gewinner"]
    make_deterministic(config.SEED)
    return name, load_final(name), sel["kalibrierung"][name]


def messen() -> None:
    name, model, cal = _model()
    df = inputs(year=YEARS[-1]).head(2000)
    texts = df["text"].to_list()
    model.predict_proba(texts[:64])  # Aufwärmen
    t0 = time.time()
    _predict(model, cal, texts)
    rate = len(texts) / (time.time() - t0)
    n_all = (
        load_questions(["year", "is_classic"])
        .filter(pl.col("is_classic") & pl.col("year").is_between(YEARS[0], YEARS[-1]))
        .height
    )
    est = n_all / rate / 60
    _state("messung", {"verfahren": name, "fragen": len(texts), "je_sekunde": round(rate, 1),
                       "fragen_gesamt": n_all, "geschaetzt_min": round(est)})  # fmt: skip
    print(f"{name}: {rate:.0f} Fragen/s → alle {n_all} Fragen ≈ {est:.0f} min (ohne Laden)")


def alle() -> None:
    ALLE.mkdir(parents=True, exist_ok=True)
    name, model, cal = _model()
    t_all = time.time()
    for y in sorted(YEARS, reverse=True):  # kleine Jahre zuerst
        path = ALLE / f"{y}.parquet"
        if path.exists():
            continue
        df = inputs(year=y)
        pc, uns = _predict(model, cal, df["text"].to_list(), f"{name} {y}")
        tmp = ALLE / f"{y}.tmp.parquet"
        _frame(df, pc, uns).write_parquet(tmp)
        tmp.replace(path)  # erst nach vollständigem Jahr sichtbar
        print(f"{y}: {df.height} Fragen fertig", flush=True)
    _state("lauf", {"verfahren": name, "datum": datetime.now().isoformat(timespec="seconds"),
                    "minuten": round((time.time() - t_all) / 60, 1)})  # fmt: skip


def wiedergabe() -> None:
    """Akzeptanz AP21: zweite Vorhersage mit dem gespeicherten Modell auf 10.000 Fragen."""
    first = pl.concat([pl.read_parquet(ALLE / f"{y}.parquet") for y in YEARS])
    ids = first.select("question_id").sample(REPRO_N, seed=config.SEED + 21)["question_id"]
    name, model, cal = _model()
    df = inputs(ids=ids.to_list())
    pc, uns = _predict(model, cal, df["text"].to_list())
    again = _frame(df, pc, uns)
    j = first.join(again, on="question_id", suffix="_2")
    same = int((j["label"] == j["label_2"]).sum())
    diff = float(max((j[f"p_{c}"] - j[f"p_{c}_2"]).abs().max() for c in CATS))
    res = {"fragen": j.height, "labels_gleich": same, "max_abweichung_p": diff,
           "unsicher_gleich": int((j["unsicher"] == j["unsicher_2"]).sum()),
           "erfuellt": same == j.height}  # fmt: skip
    _state("wiedergabe", res)
    print(res)


def pruefen() -> None:
    q = load_questions(["year", "is_classic"]).filter(
        pl.col("is_classic") & pl.col("year").is_between(YEARS[0], YEARS[-1])
    )
    n = dict(q.group_by("year").len().rows())
    rows = []
    for y in YEARS:
        d = pl.read_parquet(ALLE / f"{y}.parquet")
        assert d["question_id"].n_unique() == d.height
        rows.append({"year": y, "eingeordnet": d.height, "klassisch": n[y],
                     "gleich": d.height == n[y], "unsicher": int(d["unsicher"].sum())})  # fmt: skip
    ok = all(r["gleich"] for r in rows)
    total = sum(r["eingeordnet"] for r in rows)
    _state("summen", {"je_jahr": rows, "erfuellt": ok, "gesamt": total})
    print(pl.DataFrame(rows))
    if not ok:
        raise SystemExit("Summe je Jahr ≠ klassische Fragen je Jahr")


if __name__ == "__main__":
    step = sys.argv[1] if len(sys.argv) > 1 else "messen"
    {"messen": messen, "alle": alle, "wiedergabe": wiedergabe, "pruefen": pruefen}[step]()
