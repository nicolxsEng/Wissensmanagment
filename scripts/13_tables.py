"""AP13: alle Tabellen T1–T10 (plan.md Abschnitt 8) -> tables/<id>_<name>.{csv,md,tex}.

uv run python scripts/13_tables.py

CSV enthält ungerundete Werte, Markdown und LaTeX die formatierte Fassung (booktabs).
tables/tabellen.md fasst alle Tabellen in einer Datei zusammen.
"""

import json

import polars as pl

from sov import config
from sov.agreement import kappa_ci
from sov.coding import read_sheet
from sov.io import load_questions
from sov.pruefung import compare, question_sample, stratified_tags
from sov.tables import fmt_num, fmt_pct, write_table

P = config.PROCESSED_DIR
C = config.CODING_DIR
R = config.RESULTS_DIR
B = config.BASE_YEAR
M = config.MAIN_POST_YEAR

# Kennzahl -> (Bezeichnung, Format); Format: ("n", Stellen) oder ("pct", Stellen)
METRICS = {
    "n_questions": ("K1 Fragen", ("n", 0)),
    "answers_per_q_mean": ("K2 Antworten je Frage (Mittel)", ("n", 2)),
    "unanswered_share": ("K3 Unbeantwortet", ("pct", 1)),
    "first_answer_median_h": ("K4 Std. bis zur ersten Antwort (Median)", ("n", 1)),
    "answered_24h_share": ("K5 Antwort in 24 h", ("pct", 1)),
    "accepted_share": ("K6 Akzeptierte Antwort", ("pct", 1)),
    "body_len_median": ("K8 Textlänge ohne Code (Median)", ("n", 0)),
    "ai_share": ("K9 Mit KI-Tag", ("pct", 1)),
}
T1_SHORT = {
    "answers_per_q_mean": "K2 Antw./Frage",
    "unanswered_share": "K3 unbeantw.",
    "first_answer_median_h": "K4 Std.",
    "answered_24h_share": "K5 in 24 h",
    "accepted_share": "K6 akzept.",
    "body_len_median": "K8 Zeichen",
    "ai_share": "K9 KI-Tag",
}
VARIANTS = {
    "runde2": "Runde 2 (Hauptauswertung)",
    "runde1": "Runde 1",
    "kern": "Kern beider Runden",
    "pruef": "von der Prüfinstanz bestätigt",
}


def show(x, fmt) -> str:
    kind, d = fmt
    return fmt_pct(x, d) if kind == "pct" else fmt_num(x, d)


def metrics() -> pl.DataFrame:
    return pl.read_csv(P / "metrics_yearly.csv")


def mval(m: pl.DataFrame, pop: str, metric: str, year: int) -> float | None:
    s = m.filter(
        (pl.col("population") == pop) & (pl.col("metric") == metric) & (pl.col("year") == year)
    )
    return s["value"].item() if s.height else None


# ----------------------------------------------------------------------------- TF1
def t1() -> str:
    m = metrics()
    rows, shown = [], []
    for y in config.YEARS:
        r = {"Jahr": y, "Fragen (alle)": mval(m, "alle", "n_questions", y),
             "davon neue Typen": mval(m, "neue_typen", "n_questions", y) or 0}  # fmt: skip
        s = {"Jahr": str(y), "K1 Fragen": fmt_num(r["Fragen (alle)"], 0),
             "neue Typen": fmt_num(r["davon neue Typen"], 0)}  # fmt: skip
        for k, (_name, fmt) in list(METRICS.items())[1:]:
            v = mval(m, "klassisch", k, y)
            r[k] = v
            s[T1_SHORT[k]] = show(v, fmt)
        rows.append(r)
        shown.append(s)
    return write_table(
        "T1", "kennzahlen", pl.DataFrame(rows), pl.DataFrame(shown),
        "Kennzahlen K1–K9 je Oktober 2008–2026",
        "K1: alle Fragen, davon neue Fragetypen; K2–K9: klassische Fragen, Antworten nur im "
        "7-Tage-Fenster (plan.md 5.2). K2 Antworten je Frage (Mittel), K3 ohne Antwort, K4 Stunden "
        "bis zur ersten Antwort (Median der beantworteten), K5 Antwort innerhalb 24 h, K6 "
        "akzeptierte Antwort, K8 Zeichen ohne Code (Median), K9 mit KI-Tag. 2025/2026 nur "
        "Bestätigung (kleine Fallzahlen).",
    )  # fmt: skip


def t2() -> str:
    ch = pl.read_csv(P / "changes.csv").filter(pl.col("population") == "klassisch")
    raw, shown = [], []
    for k, (name, fmt) in METRICS.items():
        s = ch.filter(pl.col("metric") == k)
        if not s.height:
            continue
        by = {r["compare_year"]: r for r in s.iter_rows(named=True)}
        row = {"Kennzahl": name, str(B): show(by[M]["base_value"], fmt)}
        for y in (M, *config.CONFIRM_YEARS):
            r = by[y]
            row[str(y)] = show(r["compare_value"], fmt)
            row[f"Δ {y}"] = fmt_num(r["pct_change"], 1, sign=True) + " %"
            if fmt[0] == "pct":
                row[f"h {y}"] = fmt_num(r["cohens_h"], 2, sign=True)
            else:
                row[f"h {y}"] = "–"
            raw.append({"metric": k, **r})
        shown.append(row)
    return write_table(
        "T2", "veraenderung", pl.DataFrame(raw), pl.DataFrame(shown),
        f"Veränderung {B} → {M}/2025/2026 (klassische Fragen)",
        "Δ = Veränderung in %; h = Cohens h (nur Anteile). 2025/2026 nur Bestätigung.",
    )  # fmt: skip


def t3() -> str:
    fit = pl.read_csv(P / "its_fit.csv").filter(pl.col("population") == "klassisch")
    seg = pl.read_csv(P / "its_segmented.csv").filter(pl.col("population") == "klassisch")
    mark = {"darunter": " ▼", "darüber": " ▲"}
    raw, shown = [], []
    for k, (name, _fmt) in METRICS.items():
        f = fit.filter(pl.col("metric") == k)
        if not f.height:
            continue
        row = {"Kennzahl": name, "Skala": f["scale"][0]}
        for y in (2023, M):
            r = f.filter(pl.col("year") == y).row(0, named=True)
            dev = fmt_num(r["deviation_pct"], 1, sign=True) + " %"
            row[f"Abweichung {y}"] = dev + mark.get(r["outside_pi"] or "", "")
            raw.append({"metric": k, "art": "abweichung", **r})
        for term, label in (("niveau", "Niveau 2023 (β2)"), ("steigung", "Steigung (β3)")):
            r = seg.filter((pl.col("metric") == k) & (pl.col("term") == term)).row(0, named=True)
            row[label] = (
                f"{fmt_num(r['effect'], 2)} [{fmt_num(r['effect_low'], 2)}; "
                f"{fmt_num(r['effect_high'], 2)}]"
            )
            raw.append({"metric": k, "art": term, **r})
        shown.append(row)
    return write_table(
        "T3", "zeitreihe", pl.DataFrame(raw, infer_schema_length=None), pl.DataFrame(shown),
        "Unterbrochene Zeitreihe: Abweichung vom Trend 2015–2022 und segmentierte Regression",
        "Abweichung = beobachtet / fortgeschrieben − 1; ▼/▲ außerhalb des 95-%-"
        "Vorhersageintervalls. β2, β3 als Faktor (Log-Skala) bzw. Odds Ratio (Logit-Skala) mit "
        "95-%-KI; nur 12 Punkte, Autokorrelation nicht modelliert, daher beschreibend.",
    )  # fmt: skip


# ----------------------------------------------------------------------------- Kodierung
def labels(path, idcol: str) -> dict[str, str | None]:
    df = read_sheet(path)
    return dict(zip(df[idcol], df["kategorie"], strict=True))


def kappa_row(name: str, a: dict, b: dict, cats: list[str], ids=None) -> dict:
    ids = [i for i in (ids or a) if a.get(i) and b.get(i)]
    k = kappa_ci([a[i] for i in ids], [b[i] for i in ids], cats)
    ok = "erfüllt" if k["kappa"] >= config.KAPPA_MIN else "nicht erfüllt"
    return {"Vergleich": name, **k, "Kriterium": ok}


def crosstab(a: dict, b: dict, cats: list[str], name_a: str, name_b: str) -> pl.DataFrame:
    ids = [i for i in a if a.get(i) and b.get(i)]
    rows = []
    for ca in cats:
        row = {f"{name_a} \\ {name_b}": ca}
        for cb in cats:
            row[cb] = sum(a[i] == ca and b[i] == cb for i in ids)
        rows.append(row)
    return pl.DataFrame(rows)


def t4() -> str:
    tc, qc = list(config.TAG_CATEGORIES), list(config.QUESTION_CATEGORIES)
    qn, pn, ck = (config.LLM_MODELS[m] for m in ("qwen", "phi", config.LLM_CHECKER))
    tq1, tp1 = (labels(C / "tags" / f"llm_tags_{m}_v1.csv", "tag") for m in ("qwen", "phi"))
    tq, tp, tk = (labels(C / "tags" / f"llm_tags_{m}.csv", "tag")
                  for m in ("qwen", "phi", config.LLM_CHECKER))  # fmt: skip
    fq, fp, fk = (labels(C / "questions" / f"llm_fragen_{m}.csv", "code")
                  for m in ("qwen", "phi", config.LLM_CHECKER))  # fmt: skip
    groups = json.loads((P / "groups.json").read_text())
    ref_t = {t: g for g in ("G", "U") for t in groups[g]}
    ref_q = dict(
        pl.read_csv(C / "questions" / "labels_600.csv").select("code", "label").iter_rows()
    )
    sample = stratified_tags(groups, config.PRUEF_TAGS_N, config.SEED + 70)
    per = compare([tk[t] for t in sample], [ref_t[t] for t in sample], tc)["je_klasse"]
    rows = [
        kappa_row(f"Tags Runde 1 (Prompt v1): {qn} ↔ {pn}", tq1, tp1, tc),
        kappa_row(f"Tags Runde 2 (Hauptauswertung): {qn} ↔ {pn}", tq, tp, tc),
        kappa_row(f"Fragen (600): {qn} ↔ {pn}", fq, fp, qc),
        kappa_row(f"Prüfung Tags (40, D29/D30): {ck} ↔ Konsens", tk, ref_t, tc, sample),
        kappa_row(f"Prüfung Fragen (100, D29/D30): {ck} ↔ Konsens", fk, ref_q, qc,
                  question_sample()),
    ]  # fmt: skip
    shown = pl.DataFrame([
        {"Vergleich": r["Vergleich"], "n": fmt_num(r["n"], 0),
         "κ [95-%-KI]": f"{fmt_num(r['kappa'], 2)} [{fmt_num(r['ci_low'], 2)}; "
                        f"{fmt_num(r['ci_high'], 2)}]",
         "Übereinstimmung": fmt_pct(r["uebereinstimmung"], 0),
         f"κ ≥ {fmt_num(config.KAPPA_MIN, 2)}": r["Kriterium"]}
        for r in rows
    ])  # fmt: skip
    md = write_table(
        "T4", "uebereinstimmung", pl.DataFrame(rows), shown,
        "Übereinstimmung der Einordnungen (Cohens κ)",
        "Alle Einordnungen durch lokale Sprachmodelle; keine menschliche Prüfung (D30). Prüfung: "
        f"Kriterien vorab festgelegt (D29), Tags zusätzlich je Gruppe ≥ "
        f"{fmt_pct(config.PRUEF_GRUPPE_MIN, 0)} gleich (G {fmt_pct(per['G']['anteil'], 0)}, "
        f"U {fmt_pct(per['U']['anteil'], 0)}). Bootstrap-KI mit 2.000 Ziehungen.",
    )  # fmt: skip
    for sub, (a, b, cats, what) in {
        "T4a": (tq, tp, tc, "Tags, Runde 2"), "T4b": (fq, fp, qc, "Fragen (600)")
    }.items():  # fmt: skip
        ct = crosstab(a, b, cats, "Qwen", "Phi-4")
        md += "\n" + write_table(
            sub, "kreuztabelle_" + ("tags" if sub == "T4a" else "fragen"), ct,
            ct.with_columns(pl.exclude(ct.columns[0]).cast(pl.String)),
            f"Kreuztabelle {what}: Zeilen {qn}, Spalten {pn}",
            "G = Grundlagen, U = Umgebung, K = keine eindeutige Zuordnung, S = Sonstige.",
        )  # fmt: skip
    return md


def t5() -> str:
    groups = json.loads((P / "groups.json").read_text())
    names = {"G": "Grundlagen", "U": "Umgebung"}
    raw = pl.DataFrame([{"gruppe": g, "tag": t} for g in ("G", "U") for t in sorted(groups[g])])
    shown = pl.DataFrame([
        {"Gruppe": names[g], "Tags": fmt_num(len(groups[g]), 0),
         "Liste": ", ".join(sorted(groups[g]))}
        for g in ("U", "G")
    ])  # fmt: skip
    return write_table(
        "T5", "gruppen", raw, shown,
        "Gruppen der Hauptauswertung (Tags, die beide Modelle gleich einordneten)",
        "Runde 2 (Prompt v3, D25/D26); Synonyme zusammengeführt (D15).", align="lrp{11cm}",
    )  # fmt: skip


# ----------------------------------------------------------------------------- TF2
def t6() -> str:
    gi = pl.read_csv(P / "group_index.csv").filter(
        (pl.col("population") == "klassisch") & (pl.col("zaehlung") == "beide")
    )
    perm = pl.read_csv(P / "permutation.csv")
    loo = pl.read_csv(P / "leave_one_out.csv")
    plac = pl.read_csv(P / "placebo.csv")
    raw, shown = [], []
    for v, name in VARIANTS.items():
        g = gi.filter(pl.col("variante") == v)
        if not g.height:
            continue

        def ix(grp, y, g=g):
            return g.filter((pl.col("gruppe") == grp) & (pl.col("year") == y))["index"].item()

        n = {grp: g.filter((pl.col("gruppe") == grp) & (pl.col("year") == B))["n_group"].item()
             for grp in ("G", "U")}  # fmt: skip
        p24 = perm.filter((pl.col("variante") == v) & (pl.col("year") == M)).row(0, named=True)
        lv = loo.filter(pl.col("variante") == v)["abstand"]
        pl_ = plac.filter(pl.col("variante") == v).row(0, named=True)
        r = {"variante": v, "tags_g": p24["n_g"], "tags_u": p24["n_u"],
             "index_g_2024": ix("G", M), "index_u_2024": ix("U", M),
             "abstand_2023": ix("U", 2023) - ix("G", 2023), "abstand_2024": p24["beobachtet"],
             "perzentil_2024": p24["perzentil"], "p_2024": p24["p"],
             "weglassen_min": lv.min(), "weglassen_max": lv.max(),
             "placebo_abstand": pl_["beobachtet"], "placebo_p": pl_["p"],
             "fragen_g_2022": n["G"], "fragen_u_2022": n["U"]}  # fmt: skip
        raw.append(r)
        shown.append({
            "Variante": name, "Tags G/U": f"{r['tags_g']}/{r['tags_u']}",
            f"Index G {M}": fmt_num(r["index_g_2024"], 1),
            f"Index U {M}": fmt_num(r["index_u_2024"], 1),
            "Abstand 2023": fmt_num(r["abstand_2023"], 1, sign=True),
            f"Abstand {M}": fmt_num(r["abstand_2024"], 1, sign=True),
            "Perzentil (p)": f"{fmt_num(r['perzentil_2024'], 1)} ({fmt_num(r['p_2024'], 3)})",
            "Spanne Weglassen": f"{fmt_num(r['weglassen_min'], 1, sign=True)} bis "
                                f"{fmt_num(r['weglassen_max'], 1, sign=True)}",
            "Placebo 2019→2021 (p)": f"{fmt_num(r['placebo_abstand'], 1, sign=True)} "
                                     f"({fmt_num(r['placebo_p'], 2)})",
        })  # fmt: skip
    return write_table(
        "T6", "gruppenvergleich", pl.DataFrame(raw), pl.DataFrame(shown),
        f"Gruppenvergleich: Index ({B} = 100), Abstand Umgebung − Grundlagen, Gegenproben",
        "Klassische Fragen; eine Frage zählt zu jeder Gruppe, von der sie einen Tag trägt. "
        "Perzentil/p: Permutationstest mit 10.000 Zufallsgruppen gleicher Größe aus den 269 "
        "Kandidaten-Tags (einseitig). Spanne Weglassen: Abstand 2024 ohne jeweils einen Tag. "
        "Placebo: dieselbe Rechnung für 2019 → 2021.",
    )  # fmt: skip


def t7() -> str:
    v = pl.read_csv(R / "classify" / "vergleich.csv").sort("macro_f1", descending=True)
    names = {"setfit": "SetFit (Gewinner)", "tfidf_logreg": "TF-IDF + log. Regression",
             "zero_shot": "Zero-Shot (DeBERTa-v3-large)"}  # fmt: skip
    shown = pl.DataFrame([
        {"Verfahren": names.get(r["kandidat"], r["kandidat"]),
         "Macro-F1 [95-%-KI]": f"{fmt_num(r['macro_f1'], 2)} [{fmt_num(r['ci_low'], 2)}; "
                               f"{fmt_num(r['ci_high'], 2)}]",
         "Genauigkeit": fmt_pct(r["accuracy"], 0), "F1 G": fmt_num(r["f1_G"], 2),
         "F1 U": fmt_num(r["f1_U"], 2), "F1 S": fmt_num(r["f1_S"], 2),
         "Testfragen": fmt_num(r["n"], 0)}
        for r in v.iter_rows(named=True)
    ])  # fmt: skip
    return write_table(
        "T7", "klassifikation", v.drop("params"), shown,
        "Vergleich der Klassifikationsverfahren auf der gesperrten Testmenge",
        f"Referenz: Konsens der beiden Modelle; Kriterium Macro-F1 ≥ "
        f"{fmt_num(config.MACRO_F1_MIN, 2)}. Jeder Kandidat einmal auf der Testmenge "
        "ausgewertet (Sperrdatei). Nur 3 S-Testfragen, daher breites Intervall.",
    )  # fmt: skip


def t8() -> str:
    t = pl.read_csv(R / "topics" / "themen_bertopic.csv").sort("diff", descending=True)
    first = [int(s.split(",")[0]) for s in t["typisch_ids"]]
    titles = dict(
        load_questions(["question_id", "title"])
        .filter(pl.col("question_id").is_in(first))
        .iter_rows()
    )
    shown = []
    for r, qid in zip(t.iter_rows(named=True), first, strict=True):
        title = titles.get(qid, "")
        title = title if len(title) <= 45 else title[:44] + "…"
        shown.append({
            "Code": r["code"], "Name (Sprachmodell)": r["name"],
            "Beispiel (Frage-ID)": f"{title} ({qid})",
            "2015–2022": fmt_pct(r["vorher"], 1), "2023–2026": fmt_pct(r["nachher"], 1),
            "Δ Pp.": fmt_num(100 * r["diff"], 1, sign=True),
            "Prüfung A/B": f"{r['passt_A']}/{r['passt_B']}",
            "bestätigt": "ja" if r["bestanden"] else "nein",
        })  # fmt: skip
    return write_table(
        "T8", "themen", t, pl.DataFrame(shown),
        "Themen der Fragetitel (BERTopic), sortiert nach Veränderung des Anteils",
        "Je Jahr 882 Titel 2015–2026. Prüfung: passende Titel von 10 zufälligen je Modell "
        "(A = Qwen3.5-9B, B = Phi-4); bestätigt, wenn beide ≥ 8. Nur 1 von 30 bestätigt → "
        "nur als Hinweis (D28). Link: https://stackoverflow.com/q/<ID>.",
        align="lp{4.2cm}p{5.2cm}rrrrl",
    )  # fmt: skip


def t9() -> str:
    nt = pl.read_csv(P / "new_types.csv")
    shown = pl.DataFrame([
        {"Jahr": str(r["year"]), "Typ": r["typ"], "Fragen": fmt_num(r["n_questions"], 0),
         "Score 0": fmt_pct(r["score_zero_share"], 0),
         "Antworten je Frage": fmt_num(r["answers_per_q_mean"], 2),
         "unbeantwortet": fmt_pct(r["unanswered_share"], 0),
         "akzeptiert": fmt_pct(r["accepted_share"], 0),
         "geschlossen": fmt_pct(r["closed_share"], 0),
         "Textlänge": fmt_num(r["body_len_median"], 0)}
        for r in nt.iter_rows(named=True)
    ])  # fmt: skip
    return write_table(
        "T9", "neue_fragetypen", nt, shown,
        "Neue Fragetypen (advice, best-practices) ab Oktober 2025 und klassische Fragen",
        "Antworten im 7-Tage-Fenster; Score und Schließung heutige Werte. Kleine Fallzahlen.",
    )  # fmt: skip


def t10() -> str:
    ay = pl.read_csv(P / "answerers_yearly.csv")
    ag = pl.read_csv(P / "answerers_groups.csv").filter(pl.col("variante") == "runde2")
    years = (config.TREND_START, B, M, 2026)
    spec = [
        ("A1 Sichtbare Antwortende", ay, "answerers", None, ("n", 0)),
        ("Antwortende je 100 Fragen", ay, "answerers_per_100q", None, ("n", 1)),
        (f"A3 Erkennbare Expert:innen (≥ {config.EXPERT_MIN_ANSWERS} Antworten)", ay, "experts",
         None, ("n", 0)),
        ("A4 Anteil der Antworten der aktivsten 10 %", ay, "top_share_answers", None, ("pct", 1)),
        ("A5 Kontinuität (auch im Vorjahr aktiv)", ay, "continuity", None, ("pct", 1)),
        ("A2 Antwortende, Grundlagen", ag, "answerers", "G", ("n", 0)),
        ("A2 Antwortende, Umgebung", ag, "answerers", "U", ("n", 0)),
        ("A3 Expert:innen, Grundlagen", ag, "experts", "G", ("n", 0)),
        ("A3 Expert:innen, Umgebung", ag, "experts", "U", ("n", 0)),
    ]  # fmt: skip
    raw, shown = [], []
    for name, df, metric, grp, fmt in spec:
        s = df.filter(pl.col("metric") == metric)
        if grp:
            s = s.filter(pl.col("gruppe") == grp)
        val = dict(zip(s["year"], s["value"], strict=True))
        row = {"Kennzahl": name}
        for y in years:
            row[str(y)] = show(val.get(y), fmt)
        ch = 100 * (val[M] / val[B] - 1)
        row[f"Δ {B}→{M}"] = fmt_num(ch, 1, sign=True) + " %"
        shown.append(row)
        raw.append({"kennzahl": metric, "gruppe": grp or "alle",
                    **{str(y): val.get(y) for y in years}, "veraenderung_pct": ch})  # fmt: skip
    return write_table(
        "T10", "antwortende", pl.DataFrame(raw), pl.DataFrame(shown),
        "Sichtbare Antwortende (Antworten im 7-Tage-Fenster auf klassische Fragen)",
        "Konten, nicht Personen; Antworten ohne Konto nicht gezählt (D17). Gruppen: "
        "Hauptauswertung. 2026 nur Bestätigung.",
    )  # fmt: skip


def main() -> None:
    parts = [f() for f in (t1, t2, t3, t4, t5, t6, t7, t8, t9, t10)]
    head = ("# Tabellen (AP13)\n\nErzeugt mit `scripts/13_tables.py`. Je Tabelle liegen in "
            "`tables/` CSV (ungerundet), Markdown und LaTeX (booktabs).\n\n")  # fmt: skip
    (config.TABLES_DIR / "tabellen.md").write_text(head + "\n\n".join(parts), encoding="utf-8")
    print(f"{len(list(config.TABLES_DIR.glob('*.tex')))} Tabellen nach {config.TABLES_DIR}")


if __name__ == "__main__":
    main()
