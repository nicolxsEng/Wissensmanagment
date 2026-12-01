"""Zweite Messung je Frage aus Text + Tags (D35). Die bisherige Messung bleibt unverändert.

uv run python scripts/18_text_tags.py prepare   # Eingaben mit Tags (kodierte + Anwendungsfragen)
uv run python scripts/18_text_tags.py kal       # Qwen + Phi an den 30 Kalibrierungsfragen
uv run python scripts/18_text_tags.py fragen    # Qwen + Phi an den 600 Stichprobenfragen (lang)
uv run python scripts/18_text_tags.py pruef     # Ministral 3 an den 600 Fragen (lang)
uv run python scripts/18_text_tags.py agree     # Kappa, Konsens (labels_600_tags.csv), Prüfung
uv run python scripts/18_text_tags.py select    # Kreuzvalidierung NUR auf den Trainingsfragen
uv run python scripts/18_text_tags.py test      # jeder Kandidat GENAU EINMAL auf der Testmenge
uv run python scripts/18_text_tags.py apply     # Gewinner auf die Anwendungsstichprobe
uv run python scripts/18_text_tags.py report    # results/classify_tags/bericht.md

Eigene Dateien: coding/questions/llm_fragen_tags_*.csv, labels_600_tags.csv,
data/processed/classify_*_tags.parquet, classified_sample_tags.parquet,
text_tags_group_shares.csv, results/classify_tags/ (eigene Sperrdatei testlaeufe.json).
"""

import json
import sys
from datetime import datetime

import numpy as np
import polars as pl

from sov import config
from sov.agreement import crosstab, kappa_ci, landis_koch
from sov.classify.candidates import SetFitClassifier, TagRule, TfidfLogReg
from sov.classify.data import with_inputs_tags
from sov.classify.evaluate import HoldoutLock, confusion, cross_validate, macro_f1_ci
from sov.coding import read_sheet
from sov.io import load_questions, load_texts
from sov.llm import load_prompt, model_digests, run_task
from sov.pruefung import compare, question_sample, questions_confirmed

P, C = config.PROCESSED_DIR, config.CODING_DIR / "questions"
OUT = config.RESULTS_DIR / "classify_tags"
CODED = P / "classify_coded_inputs_tags.parquet"
APPLY = P / "classify_apply_inputs_tags.parquet"
LABELS = C / "labels_600_tags.csv"
PROMPT = "fragen_tags"
CATS = list(config.QUESTION_CATEGORIES)
CODERS = list(config.LLM_CODERS)
TFIDF_GRID = (0.5, 1.0, 2.0, 4.0)


def de(x: float, d: int = 2) -> str:
    return f"{x:.{d}f}".replace(".", ",")


# ----------------------------------------------------------------------------- Eingaben
def _texts_with_tags(ids: list[int]) -> pl.DataFrame:
    q = load_questions(["question_id", "tags"]).filter(pl.col("question_id").is_in(ids))
    t = (
        load_texts(["question_id", "title", "body_text", "body_code"])
        .filter(pl.col("question_id").is_in(ids))
        .collect()
    )
    return with_inputs_tags(t.join(q, on="question_id"))


def prepare() -> None:
    s = pl.read_csv(C / "stichprobe_intern.csv").select("code", "question_id", "set", "split")
    coded = s.join(_texts_with_tags(s["question_id"].to_list()), on="question_id")
    coded.select("code", "set", "split", "text").sort("code").write_parquet(CODED)
    app = pl.read_parquet(P / "classify_apply_inputs.parquet").select("question_id", "year")
    ap = app.join(_texts_with_tags(app["question_id"].to_list()), on="question_id")
    ap.select("question_id", "year", "text").write_parquet(APPLY)
    assert coded.height == s.height and ap.height == app.height, "Fragen fehlen"
    print(f"kodiert: {coded.height}, Anwendung: {ap.height} → {CODED.name}, {APPLY.name}")


def items(set_name: str) -> list[tuple[str, str]]:
    df = pl.read_parquet(CODED).filter(pl.col("set") == set_name).sort("code")
    return [(c, t[: config.LLM_INPUT_MAX_CHARS]) for c, t in df.select("code", "text").iter_rows()]


# ----------------------------------------------------------------------------- LLM
def run_models(task: str, set_name: str, keys: list[str]) -> dict[str, pl.DataFrame]:
    digests = model_digests()
    res = {}
    for k in keys:
        res[k] = run_task(task, k, items(set_name), PROMPT, CATS,
                          digest=digests.get(config.LLM_MODELS[k], "unbekannt"))  # fmt: skip
    return res


def agreement_lines(a: pl.DataFrame, b: pl.DataFrame, na: str, nb: str) -> tuple[list, dict]:
    j = a.join(b, on="id", suffix="_b").filter(
        pl.col("kategorie").is_not_null() & pl.col("kategorie_b").is_not_null()
    )
    ka = kappa_ci(j["kategorie"].to_list(), j["kategorie_b"].to_list(), CATS)
    ct = crosstab(j["kategorie"].to_list(), j["kategorie_b"].to_list(), CATS, na, nb)
    lines = [
        f"- Cohens Kappa {na} ↔ {nb}: **{de(ka['kappa'])}** [{de(ka['ci_low'])}; "
        f"{de(ka['ci_high'])}] ({landis_koch(ka['kappa'])}), Übereinstimmung "
        f"{ka['uebereinstimmung']:.0%} (n = {ka['n']})",
        "",
        f"| {na} \\ {nb} | " + " | ".join(CATS) + " |",
        "|---|" + "---|" * len(CATS),
    ]
    lines += [f"| {r[na]} | " + " | ".join(str(r[c]) for c in CATS) + " |" for r in ct.to_dicts()]
    return lines, ka


def kal() -> None:
    res = run_models("kal-fragen-tags", "kalibrierung", CODERS)
    lines, _ = agreement_lines(res[CODERS[0]], res[CODERS[1]], *CODERS)
    _, phash = load_prompt(PROMPT)
    text = "\n".join([
        "# Kalibrierung Text + Tags (D35)", "",
        f"Erzeugt: {datetime.now():%d.%m.%Y %H:%M} · Prompt `{PROMPT}` ({phash}) · 30 "
        "Kalibrierungsfragen (nicht in der Stichprobe)", "", *lines, "",
        "Abweichungen:", "",
        *[f"- `{r['id']}` {CODERS[0]}: {r['kategorie']} ({r['begruendung'][:110]}) / "
          f"{CODERS[1]}: {r['kategorie_b']} ({r['begruendung_b'][:110]})"
          for r in res[CODERS[0]].join(res[CODERS[1]], on="id", suffix="_b")
          .filter(pl.col("kategorie") != pl.col("kategorie_b")).to_dicts()],
    ])  # fmt: skip
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"kalibrierung_{phash}.md").write_text(text + "\n", encoding="utf-8")
    print(text)


def fragen() -> None:
    res = run_models("fragen-tags", "stichprobe", CODERS)
    for k, df in res.items():
        df.rename({"id": "code"}).write_csv(C / f"llm_fragen_tags_{k}.csv", separator=";",
                                            include_bom=True)  # fmt: skip
        print(f"{k}: {df.height} Einträge, ungültig {df['kategorie'].is_null().sum()}")


def pruef() -> None:
    k = config.LLM_CHECKER
    df = run_models("pruef-fragen-tags", "stichprobe", [k])[k]
    df.rename({"id": "code"}).write_csv(C / f"llm_fragen_tags_{k}.csv", separator=";",
                                        include_bom=True)  # fmt: skip
    print(f"{k}: {df.height} Einträge, ungültig {df['kategorie'].is_null().sum()}")


def _sheet(k: str) -> pl.DataFrame:
    return read_sheet(C / f"llm_fragen_tags_{k}.csv").rename({"code": "id"})


def agree() -> None:
    a, b = _sheet(CODERS[0]), _sheet(CODERS[1])
    lines, ka = agreement_lines(a, b, *CODERS)
    split = pl.read_csv(C / "split.csv")
    j = a.join(b, on="id", suffix="_b").join(split.rename({"code": "id"}), on="id")
    cons = j.filter(
        pl.col("kategorie").is_not_null() & (pl.col("kategorie") == pl.col("kategorie_b"))
    )
    cons.select(pl.col("id").alias("code"), pl.col("kategorie").alias("label"), "split").sort(
        "code").write_csv(LABELS)  # fmt: skip
    ref = dict(cons.select("id", "kategorie").iter_rows())
    chk = dict(_sheet(config.LLM_CHECKER).select("id", "kategorie").iter_rows())
    codes = [c for c in question_sample() if chk.get(c) and ref.get(c)]
    res = compare([chk[c] for c in codes], [ref[c] for c in codes], CATS)
    ok = questions_confirmed(res)
    old = pl.read_csv(C / "labels_600.csv").select("code", pl.col("label").alias("ohne_tags"))
    both = cons.select(pl.col("id").alias("code"), pl.col("kategorie").alias("mit_tags")).join(
        old, on="code")  # fmt: skip
    ct = crosstab(both["ohne_tags"].to_list(), both["mit_tags"].to_list(), CATS, "ohne", "mit")
    dist = cons.group_by("kategorie").len().sort("kategorie")
    text = [
        "# Kodierung Text + Tags (D35)", "",
        f"Erzeugt: {datetime.now():%d.%m.%Y %H:%M} · Prompt `{PROMPT}` "
        f"({load_prompt(PROMPT)[1]}) · 600 Stichprobenfragen", "",
        "## Übereinstimmung der Kodiermodelle", "", *lines, "",
        f"Konsens: {cons.height} Fragen ("
        + ", ".join(f"{r['kategorie']} {r['len']}" for r in dist.to_dicts())
        + f"); davon Test {cons.filter(pl.col('split') == 'test').height}.", "",
        "## Prüfung durch die dritte Modellfamilie (D29/D30, gleiche 100 Prüffragen)", "",
        f"- κ {config.LLM_MODELS[config.LLM_CHECKER]} ↔ Konsens: **{de(res['kappa'])}** "
        f"[{de(res['ci_low'])}; {de(res['ci_high'])}], {res['uebereinstimmung']:.0%} "
        f"(n = {res['n']}) → **{'bestätigt' if ok else 'NICHT bestätigt'}**", "",
        "## Vergleich mit der Referenz ohne Tags (Fragen, die in beiden Konsens sind)", "",
        "| ohne Tags \\ mit Tags | " + " | ".join(CATS) + " |", "|---|" + "---|" * len(CATS),
        *[f"| {r['ohne']} | " + " | ".join(str(r[c]) for c in CATS) + " |"
          for r in ct.to_dicts()],
    ]  # fmt: skip
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "kodierung.md").write_text("\n".join(text) + "\n", encoding="utf-8")
    (OUT / "kodierung.json").write_text(json.dumps(
        {"kappa_modelle": ka, "pruefung": {k: v for k, v in res.items() if k != "je_klasse"},
         "pruefung_je_klasse": res["je_klasse"], "bestaetigt": ok,
         "konsens": cons.height}, indent=2, ensure_ascii=False))  # fmt: skip
    print("\n".join(text))


# ----------------------------------------------------------------------------- Klassifikation
def load_labeled(split: str, tags: bool = True) -> tuple[list[str], list[str]]:
    lab = pl.read_csv(LABELS).select("code", "label")
    src = CODED if tags else P / "classify_coded_inputs.parquet"
    df = pl.read_parquet(src).filter(pl.col("split") == split).join(lab, on="code").sort("code")
    return df["text"].to_list(), df["label"].to_list()


def candidates(best_c: float) -> dict:
    groups = json.loads((P / "groups.json").read_text())
    return {
        "setfit_tags": (lambda: SetFitClassifier(), True),
        "setfit_ohne_tags": (lambda: SetFitClassifier(), False),
        "tfidf_tags": (lambda: TfidfLogReg(c=best_c), True),
        "tag_regel": (lambda: TagRule(groups), True),
    }


def select() -> None:
    texts, labels = load_labeled("train")
    rows = [{"kandidat": "tfidf_tags", "einstellung": f"C={c}",
             **cross_validate(lambda c=c: TfidfLogReg(c=c), texts, labels)}
            for c in TFIDF_GRID]  # fmt: skip
    best = max(rows, key=lambda r: r["macro_f1"])["einstellung"]
    OUT.mkdir(parents=True, exist_ok=True)
    pl.DataFrame(rows).write_csv(OUT / "auswahl_cv.csv")
    (OUT / "auswahl.json").write_text(json.dumps({"tfidf_tags": best}, indent=2))
    print(pl.DataFrame(rows).select("einstellung", "macro_f1", "ci_low", "ci_high"), best)


def _best_c() -> float:
    return float(json.loads((OUT / "auswahl.json").read_text())["tfidf_tags"].split("=")[1])


def test() -> None:
    lock = HoldoutLock(OUT / "testlaeufe.json")
    rows, conf = [], {}
    for name, (make, tags) in candidates(_best_c()).items():
        tr_x, tr_y = load_labeled("train", tags)
        te_x, te_y = load_labeled("test", tags)
        model = make().fit(tr_x, tr_y)
        lock.claim(name, note=f"Trainingsfragen: {len(tr_x)}, Testfragen: {len(te_x)}")
        pred = model.predict(te_x)
        params = json.dumps(getattr(model, "params", {}), ensure_ascii=False)
        rows.append({"kandidat": name, "mit_tags": tags, **macro_f1_ci(te_y, pred),
                     "params": params})  # fmt: skip
        conf[name] = confusion(te_y, pred)
    res = pl.DataFrame(rows).sort("macro_f1", descending=True)
    res.write_csv(OUT / "vergleich.csv")
    (OUT / "konfusion.json").write_text(json.dumps(conf, indent=2))
    print(res.select("kandidat", "macro_f1", "ci_low", "ci_high", "accuracy"))


def correction_identified(conf: list[list[int]]) -> bool:
    """Forman (2008) braucht für jede Klasse eine Trefferquote > 0 auf der Testmenge.

    Sonst ist die Matrix P(Vorhersage | wahr) singulär und die korrigierten Anteile sind nicht
    bestimmt (lstsq liefert dann eine beliebige Lösung). Dann gelten nur die rohen Anteile.
    """
    c = np.asarray(conf, dtype=float)
    return bool(all(c[i, i] > 0 for i in range(len(c))))


def shares(kandidat: str | None = None) -> bool:
    """Anteile je Jahr (roh mit Wilson-KI; korrigiert nur, wenn bestimmt). True = korrigiert."""
    if kandidat is None:
        v = pl.read_csv(OUT / "vergleich.csv").sort("macro_f1", descending=True)
        kandidat = v["kandidat"][0]
    out = pl.read_parquet(P / "classified_sample_tags.parquet")
    conf = json.loads((OUT / "konfusion.json").read_text())[kandidat]
    ident = correction_identified(conf)
    c = np.asarray(conf, dtype=float)
    m = (c / np.maximum(c.sum(axis=1, keepdims=True), 1)).T  # P(Vorhersage | wahr)
    rows = []
    for y in sorted(out["year"].unique().to_list()):
        s = out.filter(pl.col("year") == y)
        obs = np.array([(s["label"] == lab).mean() for lab in CATS])
        pi = np.full(len(CATS), np.nan)
        if ident:
            pi, *_ = np.linalg.lstsq(m, obs, rcond=None)
            pi = np.clip(pi, 0, 1)
            pi = pi / pi.sum()
        n = s.height
        for lab, o, a in zip(CATS, obs, pi, strict=True):
            z = 1.96
            ctr = (o + z * z / (2 * n)) / (1 + z * z / n)
            h = z * np.sqrt(o * (1 - o) / n + z * z / (4 * n * n)) / (1 + z * z / n)
            rows.append({"year": y, "label": lab, "n_year": n, "share": float(o),
                         "ci_low": float(ctr - h), "ci_high": float(ctr + h),
                         "share_adjusted": None if np.isnan(a) else float(a)})  # fmt: skip
    pl.DataFrame(rows, schema_overrides={"share_adjusted": pl.Float64}).write_csv(
        P / "text_tags_group_shares.csv"
    )
    if (OUT / "modell.json").exists():
        card = json.loads((OUT / "modell.json").read_text())
        card["korrektur_forman"] = ident
        (OUT / "modell.json").write_text(json.dumps(card, indent=2, ensure_ascii=False))
    state = "angewendet" if ident else "nicht bestimmt"
    print(f"Anteile geschrieben; Korrektur nach Forman {state}.")
    return ident


def apply() -> None:
    res = pl.read_csv(OUT / "vergleich.csv").sort("macro_f1", descending=True)
    best = res.row(0, named=True)
    make, tags = candidates(_best_c())[best["kandidat"]]
    tr_x, tr_y = load_labeled("train", tags)
    te_x, te_y = load_labeled("test", tags)
    model = make().fit(tr_x + te_x, tr_y + te_y)  # Endmodell auf allen Konsensfragen
    df = pl.read_parquet(APPLY if tags else P / "classify_apply_inputs.parquet")
    pred = model.predict(df["text"].to_list())
    out = df.select("question_id", "year").with_columns(
        label=pl.Series(pred), verfahren=pl.lit(best["kandidat"])
    )
    out.write_parquet(P / "classified_sample_tags.parquet")
    ident = shares(best["kandidat"])
    card = {"datum": datetime.now().isoformat(timespec="seconds"), "verfahren": best["kandidat"],
            "mit_tags": tags, "test_macro_f1": best["macro_f1"], "params": best["params"],
            "trainiert_auf": len(tr_x) + len(te_x), "angewendet_auf": df.height,
            "korrektur_forman": ident,
            "prompt": PROMPT, "prompt_hash": load_prompt(PROMPT)[1],
            "revisionen": {config.SETFIT_BASE_MODEL:
                           config.MODEL_REVISIONS.get(config.SETFIT_BASE_MODEL)}}  # fmt: skip
    (OUT / "modell.json").write_text(json.dumps(card, indent=2, ensure_ascii=False))
    print(f"Angewendet: {df.height} Fragen mit {best['kandidat']}.")


def _eingabe(r: dict) -> str:
    if r["kandidat"] == "tag_regel":
        return "nur Tags"
    return "Text + Tags" if r["mit_tags"] else "nur Text"


def _n_s_test() -> int:
    conf = json.loads((OUT / "konfusion.json").read_text())
    return int(sum(next(iter(conf.values()))[CATS.index("S")]))


def _f1_gu(kandidat: str) -> float:
    """Macro-F1 nur über G und U, Fragen mit wahrem S ausgelassen (wie AP10)."""
    c = np.asarray(json.loads((OUT / "konfusion.json").read_text())[kandidat], dtype=float)
    idx = [CATS.index("G"), CATS.index("U")]
    gu = c[np.ix_(idx, idx)]  # wie 10b_classify_report.py
    f1s = []
    for i in range(2):
        tp, fp, fn = gu[i, i], gu[:, i].sum() - gu[i, i], gu[i, :].sum() - gu[i, i]
        f1s.append(2 * tp / (2 * tp + fp + fn) if tp else 0.0)
    return float(np.mean(f1s))


def report() -> None:
    kod = json.loads((OUT / "kodierung.json").read_text())
    v = pl.read_csv(OUT / "vergleich.csv").sort("macro_f1", descending=True)
    best = v.row(0, named=True)
    sh = pl.read_csv(P / "text_tags_group_shares.csv")
    old = pl.read_csv(P / "text_group_shares_adjusted.csv")
    main = kod["bestaetigt"] and best["macro_f1"] >= config.MACRO_F1_MIN
    role = ("Hauptmessung für den Anteil Grundlagen/Umgebung" if main
            else "nur Gegenprobe (Kriterien nicht erfüllt)")  # fmt: skip
    lines = [
        "# Einordnung je Frage aus Text + Tags (D35)", "",
        f"Erzeugt: {datetime.now():%d.%m.%Y %H:%M}. Die bisherige Messung (Tag-Gruppen; Text "
        "ohne Tags, `results/classify/bericht.md`) bleibt unverändert bestehen.", "",
        "## Referenz (LLM-Konsens mit Tags)", "",
        f"- κ {' ↔ '.join(config.LLM_MODELS[k] for k in CODERS)}: "
        f"{de(kod['kappa_modelle']['kappa'])} [{de(kod['kappa_modelle']['ci_low'])}; "
        f"{de(kod['kappa_modelle']['ci_high'])}] (ohne Tags: 0,55)",
        f"- Konsens: {kod['konsens']} Fragen",
        f"- Prüfung Ministral 3 (100 Fragen): κ = {de(kod['pruefung']['kappa'])} → "
        f"{'bestätigt' if kod['bestaetigt'] else 'NICHT bestätigt'}", "",
        "## Kandidaten auf der gesperrten Testmenge (je einmal)", "",
        "| Kandidat | Eingabe | Macro-F1 [95-%-KI] | Genauigkeit | F1 G | F1 U | F1 S |",
        "|---|---|---|---|---|---|---|",
        *[f"| {r['kandidat']} | {_eingabe(r)} | "
          f"{de(r['macro_f1'])} [{de(r['ci_low'])}; {de(r['ci_high'])}] | "
          f"{r['accuracy']:.0%} | {de(r['f1_G'])} | {de(r['f1_U'])} | {de(r['f1_S'])} |"
          for r in v.iter_rows(named=True)],
        "",
        f"Gewinner: **{best['kandidat']}** (Macro-F1 {de(best['macro_f1'])}); Kriterium 0,70 "
        f"{'erfüllt' if best['macro_f1'] >= config.MACRO_F1_MIN else 'NICHT erfüllt'}.",
        f"**Rolle nach D35:** {role}; "
        "Tag-Gruppen und Text ohne Tags bleiben Gegenproben.", "",
        "Zur Einordnung (beschreibend, ändert die Regel nicht): Nur G und U (ohne die "
        f"{_n_s_test()} S-Testfragen) erreicht der Gewinner Macro-F1 {de(_f1_gu(best['kandidat']))}"
        " (Text ohne Tags, AP10: 0,89). Der Abstand zum Kriterium entsteht fast ganz in S: "
        "Bei so wenigen S-Testfragen entscheidet jede einzelne über F1 S zwischen 0 und 1.", "",
        "## Anteile je Jahr, im Vergleich zur Messung aus AP10", "",
        "D35 = Klassifikator, trainiert auf der Referenz mit Tags; AP10 = Klassifikator, trainiert "
        "auf der Referenz ohne Tags (unverändert). Beide auf denselben 2.000 Fragen je Jahr.", "",
    ]  # fmt: skip
    conf = json.loads((OUT / "konfusion.json").read_text())[best["kandidat"]]
    ident = correction_identified(conf)
    if not ident:
        lines += [
            "**Korrektur nach Forman (2008) nicht bestimmt:** Der Gewinner hat auf der Testmenge "
            "für mindestens eine Kategorie keine einzige Frage richtig erkannt (Trefferquote "
            + ", ".join(f"{lab} {conf[i][i]}/{sum(conf[i])}" for i, lab in enumerate(CATS))
            + "). Dann ist die Korrekturmatrix singulär, korrigierte Anteile wären beliebig. "
            "Berichtet werden deshalb nur **rohe** Anteile, zum Vergleich auch für AP10 roh.", "",
        ]  # fmt: skip
    col = "share_adjusted" if ident else "share"
    art = "korrigiert" if ident else "roh"
    lines += [
        f"| Jahr | G D35 ({art}) | U D35 ({art}) | S D35 ({art}) | G AP10 ({art}) | "
        f"U AP10 ({art}) |",
        "|---|---|---|---|---|---|",
    ]
    for y in sorted(sh["year"].unique().to_list()):

        def g(df, lab, col=col, y=y):
            r = df.filter((pl.col("year") == y) & (pl.col("label") == lab))
            return f"{100 * r[col].item():.1f} %".replace(".", ",") if r.height else "–"

        lines.append(f"| {y} | {g(sh, 'G')} | {g(sh, 'U')} | {g(sh, 'S')} | {g(old, 'G')} | "
                     f"{g(old, 'U')} |")  # fmt: skip
    (OUT / "bericht.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    step = sys.argv[1] if len(sys.argv) > 1 else "prepare"
    {"prepare": prepare, "kal": kal, "fragen": fragen, "pruef": pruef, "agree": agree,
     "select": select, "test": test, "apply": apply, "shares": shares,
     "report": report}[step]()  # fmt: skip
