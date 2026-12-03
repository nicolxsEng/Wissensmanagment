"""AP20: Klassifikator trainieren, auswählen, einmal prüfen (D39 Regel 6–8).

uv run python scripts/23_tf2_classify.py cv       # 5-fache Kreuzvalidierung NUR auf dem Pool
uv run python scripts/23_tf2_classify.py auswahl  # Gewinner, Temperatur, Schwelle -> Sperrdatei
uv run python scripts/23_tf2_classify.py final    # je Kandidat ein Endmodell auf dem ganzen Pool
uv run python scripts/23_tf2_classify.py pruefen  # jeder Kandidat GENAU EINMAL auf der Prüfmenge
uv run python scripts/23_tf2_classify.py bericht  # fehler.md, vergleich.csv, modell.json
uv run python scripts/23_tf2_classify.py alle     # cv, auswahl, final, pruefen, bericht

Kandidaten (fest, D39): TF-IDF + logistische Regression (nur C per Kreuzvalidierung), SetFit
`all-mpnet-base-v2` (Einstellungen wie D21), DeBERTa-v3-base aus weichen Labels (E5).
Eingabe: Titel, Tags, Text, Code-Auszug (wie das Panel). Referenz = Mehrheit des Panels;
Fragen ohne Mehrheit fehlen im Training und in der Bewertung (gezählt in panel.md).

Ausgaben: results/tf2_mixed/{auswahl_cv.csv, auswahl.json, testlaeufe.json (Sperre),
vergleich.csv, konfusion.json, fehler.md, fehler.json, modell.json};
data/interim/tf2_mixed/{cv_<kandidat>.npy, modelle/<kandidat>/, pruef_<kandidat>.parquet}.
"""

import importlib.metadata
import json
import os
import platform
import sys
import time
from datetime import datetime

os.environ.setdefault("HF_HUB_OFFLINE", "1")  # nur lokal vorhandene, festgelegte Revisionen
os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")  # vor dem ersten CUDA-Aufruf

import joblib  # noqa: E402
import numpy as np  # noqa: E402
import polars as pl  # noqa: E402
from sklearn.model_selection import StratifiedKFold  # noqa: E402

from sov import config  # noqa: E402
from sov.calibration import (  # noqa: E402
    ece,
    fit_temperature,
    softmax,
    to_logits,
    unsure_threshold,
)
from sov.classify.candidates import SetFitClassifier, TfidfLogReg  # noqa: E402
from sov.classify.encoder import DebertaSoft  # noqa: E402
from sov.classify.evaluate import HoldoutLock, confusion, macro_f1_ci  # noqa: E402
from sov.classify.final import MODELS, calibrate, load_final, selection  # noqa: E402
from sov.device import make_deterministic, torch_device  # noqa: E402
from sov.tf2 import choose, soft_labels, wilson  # noqa: E402

OUT = config.TF2_DIR
INTERIM = config.TF2_INTERIM
TF2 = config.CODING_DIR / "questions" / "tf2"
CATS = list(config.QUESTION_CATEGORIES)
NAMES = ("tfidf", "setfit", "deberta")  # vom einfachsten zum aufwendigsten (Regel bei Gleichstand)
TFIDF_GRID = (0.5, 1.0, 2.0, 4.0)
TIE = 0.01  # D39: Abstand < 0,01 -> das einfachere Verfahren
LOCK = OUT / "testlaeufe.json"
PACKAGES = ("torch", "transformers", "setfit", "sentence-transformers", "scikit-learn", "polars")


def de(x: float, d: int = 2) -> str:
    return f"{x:.{d}f}".replace(".", ",")


def pct(x: float, d: int = 1) -> str:
    return f"{100 * x:.{d}f} %".replace(".", ",")


def period(y: int) -> str:
    for a, b in config.TF2_PERIODS:
        if a <= y <= b:
            return f"{a}–{b}"
    raise ValueError(y)


# ----------------------------------------------------------------------------- Daten
def _data(teil: str) -> pl.DataFrame:
    panel = pl.read_csv(TF2 / "panel.csv")
    s = pl.read_csv(TF2 / "stichprobe_intern.csv").select("code", "year")
    inp = pl.read_parquet(INTERIM / "eingaben.parquet")
    return (panel.filter((pl.col("teil") == teil) & pl.col("label").is_not_null())
            .join(inp, on="code").join(s, on="code").sort("code"))  # fmt: skip


def pool() -> pl.DataFrame:
    return _data("pool")


def pruefmenge() -> pl.DataFrame:
    """Nur nach der Auswahl (Eintrag „auswahl“ in der Sperrdatei) zugänglich."""
    runs = json.loads(LOCK.read_text()) if LOCK.exists() else {}
    if "auswahl" not in runs:
        raise PermissionError("Prüfmenge gesperrt: erst `auswahl` (D39 Regel 6).")
    return _data("pruef")


def _soft(df: pl.DataFrame) -> np.ndarray:
    return soft_labels(df.select([f"n_{c}" for c in CATS]).to_numpy().astype(float))


def make(name: str, c: float | None = None):
    if name == "tfidf":
        return TfidfLogReg(c=c if c is not None else 1.0)
    if name == "setfit":
        return SetFitClassifier()  # D21: 256 Token, 10 Iterationen, 1 Epoche
    if name == "deberta":
        return DebertaSoft()
    raise KeyError(name)


def _fit(model, name: str, texts: list[str], labels: list[str], soft: np.ndarray):
    if name == "deberta":
        return model.fit(texts, labels, soft)
    return model.fit(texts, labels)


# ----------------------------------------------------------------------------- cv
def _folds(labels: list[str]) -> list[tuple[np.ndarray, np.ndarray]]:
    skf = StratifiedKFold(n_splits=config.TF2_CV_FOLDS, shuffle=True, random_state=config.SEED)
    return list(skf.split(np.zeros(len(labels)), labels))


def _oof(
    name: str, df: pl.DataFrame, c: float | None = None, resume: bool = False
) -> tuple[np.ndarray, float]:
    """Vorhersagen außerhalb der Falte. Mit `resume` wird jede Falte gesichert und beim
    nächsten Aufruf übernommen; jedes Training setzt seinen Seed selbst, deshalb ist das
    Ergebnis dasselbe wie in einem durchgehenden Lauf."""
    texts, labels, soft = df["text"].to_list(), df["label"].to_list(), _soft(df)
    probs = np.zeros((len(texts), len(CATS)))
    sec = 0.0
    for k, (tr, te) in enumerate(_folds(labels), 1):
        part = INTERIM / f"cv_{name}_falte{k}.npz"
        if resume and part.exists():
            z = np.load(part)
            assert np.array_equal(z["te"], te), f"Falte {k} passt nicht zum Pool"
            probs[te], sec = z["probs"], sec + float(z["sekunden"])
            print(f"  {name}: Falte {k}/{config.TF2_CV_FOLDS} aus Zwischenstand", flush=True)
            continue
        t0 = time.perf_counter()
        m = _fit(make(name, c), name, [texts[i] for i in tr], [labels[i] for i in tr], soft[tr])
        probs[te] = m.predict_proba([texts[i] for i in te])
        dt = time.perf_counter() - t0
        sec += dt
        if resume:
            np.savez(part, probs=probs[te], te=te, sekunden=dt)
        print(f"  {name}{'' if c is None else f' C={c}'}: Falte {k}/{config.TF2_CV_FOLDS} "
              f"({dt:.0f} s, zusammen {sec:.0f} s)", flush=True)  # fmt: skip
        del m
        _free_gpu()
    return probs, sec


def _free_gpu() -> None:
    try:
        import torch  # noqa: PLC0415

        if torch.cuda.is_available():
            torch.cuda.empty_cache()
    except ImportError:
        pass


def cv() -> None:
    df = pool()
    labels = df["label"].to_list()
    INTERIM.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    best_c, best_f1 = None, -1.0
    for c in TFIDF_GRID:
        probs, sec = _oof("tfidf", df, c)
        r = macro_f1_ci(labels, [CATS[i] for i in probs.argmax(axis=1)])
        rows.append({"kandidat": "tfidf", "einstellung": f"C={c}", "sekunden": round(sec, 1), **r})
        if r["macro_f1"] > best_f1:
            best_c, best_f1 = c, r["macro_f1"]
            np.save(INTERIM / "cv_tfidf.npy", probs)
    for name in ("setfit", "deberta"):
        npy, meta = INTERIM / f"cv_{name}.npy", INTERIM / f"cv_{name}.json"
        if npy.exists() and meta.exists():  # Kandidat schon fertig (Fortsetzen nach Abbruch)
            probs, sec = np.load(npy), float(json.loads(meta.read_text())["sekunden"])
            print(f"  {name}: Kreuzvalidierung aus Zwischenstand ({sec:.0f} s)", flush=True)
        else:
            probs, sec = _oof(name, df, resume=True)
            np.save(npy, probs)
            meta.write_text(json.dumps({"sekunden": round(sec, 1)}))
        r = macro_f1_ci(labels, [CATS[i] for i in probs.argmax(axis=1)])
        rows.append({"kandidat": name, "einstellung": "fest", "sekunden": round(sec, 1), **r})
    pl.DataFrame(rows).write_csv(OUT / "auswahl_cv.csv")
    (INTERIM / "cv_codes.json").write_text(json.dumps({"codes": df["code"].to_list(),
                                                       "tfidf_C": best_c}))  # fmt: skip
    print(pl.DataFrame(rows).select("kandidat", "einstellung", "macro_f1", "ci_low", "ci_high"))


# ----------------------------------------------------------------------------- auswahl
def auswahl() -> None:
    lock = HoldoutLock(LOCK)
    df = pool()
    meta = json.loads((INTERIM / "cv_codes.json").read_text())
    assert meta["codes"] == df["code"].to_list(), "Pool hat sich seit der Kreuzvalidierung geändert"
    y = np.array([CATS.index(x) for x in df["label"].to_list()])
    cvr = pl.read_csv(OUT / "auswahl_cv.csv")
    scores = {}
    for name in NAMES:
        sub = cvr.filter(pl.col("kandidat") == name)
        scores[name] = float(sub["macro_f1"].max())
    winner = choose(scores, NAMES, TIE)
    cal = {}
    for name in NAMES:
        probs = np.load(INTERIM / f"cv_{name}.npy")
        z = to_logits(probs)
        t = fit_temperature(z, y)
        pc = softmax(z, t)
        thr = unsure_threshold(pc.max(axis=1), config.TF2_UNSURE_SHARE)
        cal[name] = {"temperatur": t, "schwelle_unsicher": thr,
                     "ece_vorher": ece(probs, y), "ece_nachher": ece(pc, y)}  # fmt: skip
    res = {"datum": datetime.now().isoformat(timespec="seconds"), "cv_macro_f1": scores,
           "gewinner": winner, "regel": "höchster Macro-F1 der Kreuzvalidierung; bei Abstand "
           f"< {TIE} das einfachere Verfahren (Reihenfolge {', '.join(NAMES)})",
           "tfidf_C": meta["tfidf_C"], "kalibrierung": cal, "pool_n": df.height}  # fmt: skip
    (OUT / "auswahl.json").write_text(json.dumps(res, indent=2, ensure_ascii=False) + "\n",
                                      encoding="utf-8")  # fmt: skip
    lock.claim("auswahl", note=f"Gewinner {winner} (CV Macro-F1 {scores[winner]:.4f}); "
               f"festgelegt vor dem Öffnen der Prüfmenge")  # fmt: skip
    print(json.dumps(res, indent=2, ensure_ascii=False))


# ----------------------------------------------------------------------------- final
def final() -> None:
    sel = json.loads((OUT / "auswahl.json").read_text(encoding="utf-8"))
    df = pool()
    texts, labels, soft = df["text"].to_list(), df["label"].to_list(), _soft(df)
    sec_file = INTERIM / "final_sekunden.json"
    secs = json.loads(sec_file.read_text()) if sec_file.exists() else {}
    for name in NAMES:
        if name in secs and (MODELS / name).exists():  # Fortsetzen nach Abbruch
            print(f"{name}: Endmodell schon gespeichert", flush=True)
            continue
        make_deterministic(config.SEED)
        t0 = time.perf_counter()
        m = _fit(make(name, sel["tfidf_C"]), name, texts, labels, soft)
        secs[name] = round(time.perf_counter() - t0, 1)
        d = MODELS / name
        d.mkdir(parents=True, exist_ok=True)
        if name == "tfidf":
            joblib.dump(m.pipe, d / "pipe.joblib")
        elif name == "setfit":
            m.model.save_pretrained(str(d))
        else:
            m.save(d)
        sec_file.write_text(json.dumps(secs))  # nach jedem Modell sichern
        print(f"{name}: Endmodell trainiert ({secs[name]} s) → {d}", flush=True)
        del m
        _free_gpu()


def calibrated(name: str, texts: list[str]) -> tuple[np.ndarray, np.ndarray]:
    """Kalibrierte Wahrscheinlichkeiten und „unsicher“ mit dem gespeicherten Endmodell."""
    return calibrate(load_final(name).predict_proba(texts), selection()["kalibrierung"][name])


# ----------------------------------------------------------------------------- pruefen
def pruefen() -> None:
    lock = HoldoutLock(LOCK)
    df = pruefmenge()
    texts, ref = df["text"].to_list(), df["label"].to_list()
    rows, conf = [], {}
    for name in NAMES:
        lock.claim(name, note=f"Endmodell (ganzer Pool); Prüffragen mit Mehrheit: {df.height}")
        pc, uns = calibrated(name, texts)
        pred = [CATS[i] for i in pc.argmax(axis=1)]
        rows.append({"kandidat": name, **macro_f1_ci(ref, pred)})
        conf[name] = confusion(ref, pred)
        df.select("code", "year", "label", "sicherheit", "text").with_columns(
            pred=pl.Series(pred),
            **{f"p_{c}": pl.Series(pc[:, i]) for i, c in enumerate(CATS)},
            unsicher=pl.Series(uns),
        ).write_parquet(INTERIM / f"pruef_{name}.parquet")
        _free_gpu()
    pl.DataFrame(rows).write_csv(OUT / "vergleich.csv")
    (OUT / "konfusion.json").write_text(json.dumps(conf, indent=2))
    print(pl.DataFrame(rows).select("kandidat", "macro_f1", "ci_low", "ci_high", "accuracy"))


# ----------------------------------------------------------------------------- bericht
def _dev_rows(d: pl.DataFrame, col: str, order: list[str] | None = None) -> list[dict]:
    """Abweichung von der Panel-Mehrheit je Ausprägung von `col`, mit Wilson-Intervall."""
    g = (d.with_columns(abw=(pl.col("pred") != pl.col("label")))
         .group_by(col).agg(n=pl.len(), k=pl.col("abw").sum()))  # fmt: skip
    vals = order or sorted(g[col].to_list())
    out = []
    for v in vals:
        r = g.filter(pl.col(col) == v)
        if r.height:
            k, n = int(r["k"].item()), int(r["n"].item())
            p, lo, hi = wilson(k, n)
            out.append({"gruppe": str(v), "n": n, "abweichend": k, "anteil": p,
                        "ci_low": lo, "ci_high": hi})  # fmt: skip
    return out


def breakdown(name: str) -> dict:
    d = pl.read_parquet(INTERIM / f"pruef_{name}.parquet")
    pool_len = pool()["text"].str.len_chars().to_numpy()
    cuts = np.quantile(pool_len, [0.2, 0.4, 0.6, 0.8]).tolist()
    d = d.with_columns(
        zeitraum=pl.col("year").map_elements(period, return_dtype=pl.String),
        laenge=pl.Series([f"Q{int(i) + 1}" for i in np.searchsorted(
            cuts, d["text"].str.len_chars().to_numpy(), side="right")]),
        sicher=pl.when(pl.col("unsicher")).then(pl.lit("unsicher")).otherwise(pl.lit("sicher")),
    )  # fmt: skip
    y = np.array([CATS.index(x) for x in d["label"].to_list()])
    pc = d.select([f"p_{c}" for c in CATS]).to_numpy()
    k_all = int((d["pred"] != d["label"]).sum())
    return {
        "gesamt": dict(zip(("anteil", "ci_low", "ci_high"), wilson(k_all, d.height),
                           strict=True)) | {"n": d.height, "abweichend": k_all},
        "zeitraum": _dev_rows(d, "zeitraum"),
        "sicherheit": _dev_rows(d, "sicherheit", ["3:0", "2:1"]),
        "sicher": _dev_rows(d, "sicher", ["sicher", "unsicher"]),
        "laenge": _dev_rows(d, "laenge", ["Q1", "Q2", "Q3", "Q4", "Q5"]),
        "laenge_grenzen_zeichen": cuts,
        "ece_pruef_kalibriert": ece(pc, y),
        "anteil_unsicher_pruef": float(d["unsicher"].mean()),
    }  # fmt: skip


def bericht() -> None:
    sel = json.loads((OUT / "auswahl.json").read_text(encoding="utf-8"))
    panel = json.loads((OUT / "panel.json").read_text(encoding="utf-8"))
    v = pl.read_csv(OUT / "vergleich.csv")
    cvr = pl.read_csv(OUT / "auswahl_cv.csv")
    win = sel["gewinner"]
    wr = v.filter(pl.col("kandidat") == win).row(0, named=True)
    crit_a = bool(panel["kriterium_a"]["erfuellt"])
    crit_b = wr["macro_f1"] >= config.MACRO_F1_MIN
    role = ("Hauptmessung für TF2 (Kriterien a und b erfüllt)" if crit_a and crit_b
            else "keine Hauptmessung (D39 Regel 8): alle drei Wege nebeneinander")  # fmt: skip
    br = {n: breakdown(n) for n in NAMES}
    unsure_valid = _unsure_more_deviations(br[win]["sicher"])
    fehler = {"gewinner": win, "kriterium_b": {"macro_f1": wr["macro_f1"], "erfuellt": crit_b},
              "kriterium_a": crit_a, "rolle": role, "hauptmessung": crit_a and crit_b,
              "unsicher_mehr_abweichungen": unsure_valid, "je_kandidat": br}  # fmt: skip
    (OUT / "fehler.json").write_text(json.dumps(fehler, indent=2, ensure_ascii=False) + "\n",
                                     encoding="utf-8")  # fmt: skip
    _model_card(sel, wr, role)
    _write_md(sel, v, cvr, br, fehler)


def _unsure_more_deviations(rows: list[dict]) -> bool:
    """D39 Regel 10: „unsicher“ weicht nachweislich häufiger ab (Intervalle überlappen nicht)."""
    r = {x["gruppe"]: x for x in rows}
    if "sicher" not in r or "unsicher" not in r:
        return False
    return r["unsicher"]["ci_low"] > r["sicher"]["ci_high"]


def _model_card(sel: dict, wr: dict, role: str) -> None:
    secs = json.loads((INTERIM / "final_sekunden.json").read_text())
    win = sel["gewinner"]
    params = {"tfidf": {"C": sel["tfidf_C"], "ngram": "1–2", "class_weight": "balanced"},
              "setfit": make("setfit").params, "deberta": make("deberta").params}[win]  # fmt: skip
    card = {
        "datum": datetime.now().isoformat(timespec="seconds"), "verfahren": win,
        "einstellungen": params, "seed": config.SEED,
        "revisionen": {m: config.MODEL_REVISIONS.get(m) for m in
                       (config.SETFIT_BASE_MODEL, config.TF2_ENCODER)},
        "pakete": {p: importlib.metadata.version(p) for p in PACKAGES},
        "python": platform.python_version(), "geraet": torch_device(),
        "trainiert_auf": sel["pool_n"], "laufzeit_endmodell_s": secs.get(win),
        "temperatur": sel["kalibrierung"][win]["temperatur"],
        "schwelle_unsicher": sel["kalibrierung"][win]["schwelle_unsicher"],
        "cv_macro_f1": sel["cv_macro_f1"][win], "pruef_macro_f1": wr["macro_f1"],
        "pruef_ci": [wr["ci_low"], wr["ci_high"]], "rolle": role,
        "prompt_referenz": config.TF2_PROMPT, "prompt_hash": config.TF2_PROMPT_HASH,
    }  # fmt: skip
    (OUT / "modell.json").write_text(json.dumps(card, indent=2, ensure_ascii=False) + "\n",
                                     encoding="utf-8")  # fmt: skip


def _write_md(sel, v, cvr, br, fehler) -> None:
    win = sel["gewinner"]
    lab = {"tfidf": "TF-IDF + log. Regression", "setfit": "SetFit (mpnet)",
           "deberta": "DeBERTa-v3-base (weiche Labels)"}  # fmt: skip
    cvbest = {n: cvr.filter(pl.col("kandidat") == n).sort("macro_f1", descending=True).row(
        0, named=True) for n in NAMES}  # fmt: skip
    lines = [
        "# Klassifikator der neuen TF2-Runde (AP20, D39)", "",
        f"Erzeugt: {datetime.now():%d.%m.%Y %H:%M}. Referenz = Mehrheit von Qwen3.5-9B, Phi-4 und "
        "Ministral 3 (keine menschliche Prüfung, D40). „Abweichung“ = anderes Label als die "
        "Panel-Mehrheit (D39 Regel 11).", "",
        "## Auswahl per Kreuzvalidierung (nur Pool)", "",
        f"Pool mit Mehrheit: {sel['pool_n']} Fragen; {config.TF2_CV_FOLDS} Falten, Seed "
        f"{config.SEED}. Regel: {sel['regel']}.", "",
        "| Kandidat | Macro-F1 Kreuzvalidierung [95-%-KI] | Macro-F1 Prüfmenge [95-%-KI] | "
        "Genauigkeit Prüfmenge | F1 G / U / S (Prüfmenge) | Temperatur | ECE vorher → nachher |",
        "|---|---|---|---|---|---|---|",
    ]  # fmt: skip
    for n in NAMES:
        c, r = cvbest[n], v.filter(pl.col("kandidat") == n).row(0, named=True)
        k = sel["kalibrierung"][n]
        extra = f" ({c['einstellung']})" if n == "tfidf" else ""
        lines.append(
            f"| {lab[n]}{extra}{' **(gewählt)**' if n == win else ''} | {de(c['macro_f1'])} "
            f"[{de(c['ci_low'])}; {de(c['ci_high'])}] | {de(r['macro_f1'])} [{de(r['ci_low'])}; "
            f"{de(r['ci_high'])}] | {pct(r['accuracy'])} | {de(r['f1_G'])} / {de(r['f1_U'])} / "
            f"{de(r['f1_S'])} | {de(k['temperatur'])} | {de(k['ece_vorher'], 3)} → "
            f"{de(k['ece_nachher'], 3)} |")  # fmt: skip
    kb = fehler["kriterium_b"]
    lines += [
        "", f"**Kriterium (b):** Macro-F1 des gewählten Verfahrens auf der Prüfmenge "
        f"{de(kb['macro_f1'])} → **{'erfüllt' if kb['erfuellt'] else 'NICHT erfüllt'}** "
        f"(Schwelle {de(config.MACRO_F1_MIN)}). Kriterium (a) (`panel.md`): "
        f"**{'erfüllt' if fehler['kriterium_a'] else 'NICHT erfüllt'}**.",
        f"**Rolle nach D39 Regel 8:** {fehler['rolle']}.", "",
        "Jeder Kandidat wurde genau einmal auf der Prüfmenge ausgewertet (Sperrdatei "
        "`testlaeufe.json`); der Gewinner stand vorher fest. Die Werte der anderen Kandidaten "
        "sind nur berichtet.", "",
        f"## Abweichung von der Panel-Mehrheit auf der Prüfmenge ({lab[win]})", "",
        "| Gruppe | Fragen | abweichend | Anteil [95-%-KI] |", "|---|---|---|---|",
    ]  # fmt: skip
    b = br[win]
    g = b["gesamt"]
    lines.append(f"| alle | {g['n']} | {g['abweichend']} | {pct(g['anteil'])} "
                 f"[{pct(g['ci_low'])}; {pct(g['ci_high'])}] |")  # fmt: skip
    names = {"zeitraum": "Zeitraum", "sicherheit": "Panel", "sicher": "Klassifikator",
             "laenge": "Länge"}  # fmt: skip
    for key, title in names.items():
        for r in b[key]:
            gl = {"3:0": "einstimmig (3:0)", "2:1": "Grenzfall (2:1)"}.get(r["gruppe"], r["gruppe"])
            lines.append(f"| {title}: {gl} | {r['n']} | {r['abweichend']} | {pct(r['anteil'])} "
                         f"[{pct(r['ci_low'])}; {pct(r['ci_high'])}] |")  # fmt: skip
    lines += [
        "", "Länge = Zeichen der Eingabe; Grenzen der Fünftel aus dem Pool: "
        + ", ".join(de(x, 0) for x in b["laenge_grenzen_zeichen"]) + ".",
        f"Kalibrierung auf der Prüfmenge: ECE {de(b['ece_pruef_kalibriert'], 3)}; als unsicher "
        f"markiert: {pct(b['anteil_unsicher_pruef'])} (Schwelle aus dem Pool: "
        f"{de(sel['kalibrierung'][win]['schwelle_unsicher'], 3)}).",
        f"„Unsicher“ weicht nachweislich häufiger ab (Intervalle überlappen nicht): "
        f"**{'ja' if fehler['unsicher_mehr_abweichungen'] else 'nein'}** → Gegenprobe „unsichere "
        f"10 % weglassen“ {'gültig' if fehler['unsicher_mehr_abweichungen'] else 'nicht gültig'} "
        "(D39 Regel 10).",
    ]  # fmt: skip
    (OUT / "fehler.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


def alle() -> None:
    for step in (cv, auswahl, final, pruefen, bericht):
        print(f"== {step.__name__} ==", flush=True)
        step()


if __name__ == "__main__":
    step = sys.argv[1] if len(sys.argv) > 1 else "cv"
    {"cv": cv, "auswahl": auswahl, "final": final, "pruefen": pruefen, "bericht": bericht,
     "alle": alle}[step]()  # fmt: skip
