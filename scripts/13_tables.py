"""AP13: alle Tabellen T0–T10, T7b, T7c (plan.md Abschnitt 8) -> tables/<id>_<name>.{csv,md,tex}.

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


# ----------------------------------------------------------------------------- Daten
def t0() -> str:
    """Datengrundlage je Oktober: alle Fallzahlen an einer Stelle (Feedback der Betreuerin)."""
    from sov.groups import has_any  # noqa: PLC0415
    from sov.io import load_answers  # noqa: PLC0415

    groups = json.loads((P / "groups.json").read_text())
    q = load_questions(["question_id", "year", "tags", "is_classic", "is_new_type", "score"])
    q = q.with_columns(g=has_any(groups["G"]), u=has_any(groups["U"]))
    qa = q.group_by("year").agg(
        fragen=pl.len(),
        klassisch=pl.col("is_classic").sum(),
        neue_typen=pl.col("is_new_type").sum(),
        score_ge_1=(pl.col("is_classic") & (pl.col("score") >= 1)).sum(),
        nur_g=(pl.col("is_classic") & pl.col("g") & ~pl.col("u")).sum(),
        nur_u=(pl.col("is_classic") & pl.col("u") & ~pl.col("g")).sum(),
        beide=(pl.col("is_classic") & pl.col("g") & pl.col("u")).sum(),
        keine=(pl.col("is_classic") & ~pl.col("g") & ~pl.col("u")).sum(),
    )
    a = (
        load_answers(["year", "in_window", "owner_user_id"])
        .group_by("year")
        .agg(antworten=pl.len(), antworten_fenster=pl.col("in_window").sum())
    )
    samp = pl.read_csv(C / "questions" / "stichprobe_intern.csv").filter(
        pl.col("set") == "stichprobe"
    )
    kod = dict(samp.group_by("year").len().iter_rows())
    kl = dict(pl.read_parquet(P / "classified_sample.parquet").group_by("year").len().iter_rows())
    th = dict(pl.read_parquet(P / "topic_titles.parquet").group_by("year").len().iter_rows())
    df = (
        qa.join(a, on="year", how="left")
        .sort("year")
        .with_columns(
            llm_kodiert=pl.col("year").replace_strict(kod, default=0),
            klassifiziert=pl.col("year").replace_strict(kl, default=0),
            themen_titel=pl.col("year").replace_strict(th, default=0),
        )
    )
    cols = {
        "year": "Jahr", "fragen": "Fragen", "neue_typen": "davon neue Typen",
        "score_ge_1": "Score ≥ 1", "antworten": "Antworten",
        "antworten_fenster": "im 7-Tage-Fenster",
        "nur_g": "nur G-Tag", "nur_u": "nur U-Tag", "beide": "G und U", "keine": "keine Gruppe",
        "llm_kodiert": "LLM-kodiert", "klassifiziert": "klassifiziert",
        "themen_titel": "Themen-Titel",
    }  # fmt: skip
    shown = df.select(
        [pl.col("year").cast(pl.String).alias("Jahr")]
        + [pl.col(c).map_elements(lambda v: fmt_num(v, 0), return_dtype=pl.String).alias(n)
           for c, n in cols.items() if c != "year"]
    )  # fmt: skip
    return write_table(
        "T0", "datengrundlage", df, shown,
        "Datengrundlage je Oktober 2008–2026 (Fallzahlen)",
        "Vollerhebung über die Stack Exchange API (Download 11.–14.11.2026). Gruppenspalten: "
        "klassische Fragen nach Tags der Hauptauswertung (G 155, U 14 Tags; „G und U“ zählt in "
        "beiden Gruppen). Stichproben: LLM-kodiert = Referenzfragen (50 je Jahr 2015–2026), "
        "klassifiziert = 2.000 je Jahr (2026 alle klassischen ohne die LLM-kodierten), Themen = "
        "882 Titel je Jahr. Gelöschte Fragen "
        "und Antworten sind nicht enthalten.",
    )  # fmt: skip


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
def arrow(a: float, b: float) -> str:
    return f"{fmt_num(a, 0)} → {fmt_num(b, 0)}"


def t6() -> str:
    """Gruppenvergleich ohne Index (D34): Fragen je Gruppe absolut, Veränderung in %, Differenz in
    Prozentpunkten mit Permutationstest; Gegenproben in derselben Einheit."""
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

        def n(grp, y, g=g):
            return g.filter((pl.col("gruppe") == grp) & (pl.col("year") == y))["n_group"].item()

        def sh(grp, y, g=g):
            return g.filter((pl.col("gruppe") == grp) & (pl.col("year") == y))["share"].item()

        p24 = perm.filter((pl.col("variante") == v) & (pl.col("year") == M)).row(0, named=True)
        lv = loo.filter(pl.col("variante") == v)["abstand_pp"]
        pl_ = plac.filter(pl.col("variante") == v).row(0, named=True)
        r = {"variante": v, "tags_g": p24["n_g"], "tags_u": p24["n_u"],
             "fragen_g_2022": n("G", B), "fragen_g_2024": n("G", M),
             "fragen_u_2022": n("U", B), "fragen_u_2024": n("U", M),
             "veraenderung_g_pct": 100 * (n("G", M) / n("G", B) - 1),
             "veraenderung_u_pct": 100 * (n("U", M) / n("U", B) - 1),
             "anteil_g_2022": sh("G", B), "anteil_g_2024": sh("G", M),
             "anteil_u_2022": sh("U", B), "anteil_u_2024": sh("U", M),
             "differenz_pp_2024": p24["beobachtet_pp"], "perzentil_2024": p24["perzentil"],
             "p_2024": p24["p"], "weglassen_min_pp": lv.min(), "weglassen_max_pp": lv.max(),
             "placebo_pp": pl_["beobachtet_pp"], "placebo_p": pl_["p"]}  # fmt: skip
        raw.append(r)
        shown.append({
            "Variante": name, "Tags G/U": f"{r['tags_g']}/{r['tags_u']}",
            f"Fragen G {B}→{M}": arrow(r["fragen_g_2022"], r["fragen_g_2024"]),
            "Δ G": fmt_num(r["veraenderung_g_pct"], 1, sign=True) + " %",
            f"Fragen U {B}→{M}": arrow(r["fragen_u_2022"], r["fragen_u_2024"]),
            "Δ U": fmt_num(r["veraenderung_u_pct"], 1, sign=True) + " %",
            "Anteil U": f"{fmt_pct(r['anteil_u_2022'])} → {fmt_pct(r['anteil_u_2024'])}",
            "Δ U − Δ G (p)": f"{fmt_num(r['differenz_pp_2024'], 1, sign=True)} Pp. "
                             f"({fmt_num(r['p_2024'], 3)})",
            "Weglassen": f"{fmt_num(r['weglassen_min_pp'], 1, sign=True)} bis "
                         f"{fmt_num(r['weglassen_max_pp'], 1, sign=True)}",
            "Placebo 2019→2021 (p)": f"{fmt_num(r['placebo_pp'], 1, sign=True)} "
                                     f"({fmt_num(r['placebo_p'], 2)})",
        })  # fmt: skip
    return write_table(
        "T6", "gruppenvergleich", pl.DataFrame(raw), pl.DataFrame(shown),
        f"Gruppenvergleich: Fragen je Gruppe {B} und {M}, Veränderung und Gegenproben",
        "Klassische Fragen; eine Frage zählt zu jeder Gruppe, von der sie einen Tag trägt. "
        "Δ U − Δ G: um wie viele Prozentpunkte Umgebungsfragen weniger stark zurückgehen; p aus "
        "dem Permutationstest mit 10.000 Zufallsgruppen gleicher Größe aus den 269 "
        "Kandidaten-Tags (einseitig). Weglassen: Spanne ohne jeweils einen Tag. Placebo: dieselbe "
        "Rechnung für 2019 → 2021 vor ChatGPT.",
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


def t7b() -> str:
    """Variante Text + Tags (D35): Referenz, Prüfung und Kandidaten auf der neuen Testmenge."""
    d = R / "classify_tags"
    if not (d / "vergleich.csv").exists():
        return ""
    kod = json.loads((d / "kodierung.json").read_text())
    v = pl.read_csv(d / "vergleich.csv").sort("macro_f1", descending=True)
    names = {"setfit_tags": "SetFit", "setfit_ohne_tags": "SetFit", "tfidf_tags":
             "TF-IDF + log. Regression", "tag_regel": "Tag-Regel (nur Tag-Gruppen)"}  # fmt: skip
    shown = pl.DataFrame([
        {"Verfahren": names.get(r["kandidat"], r["kandidat"]) + (" (Gewinner)" if i == 0 else ""),
         "Eingabe": ("nur Tags" if r["kandidat"] == "tag_regel"
                     else "Text + Tags" if r["mit_tags"] else "nur Text"),
         "Macro-F1 [95-%-KI]": f"{fmt_num(r['macro_f1'], 2)} [{fmt_num(r['ci_low'], 2)}; "
                               f"{fmt_num(r['ci_high'], 2)}]",
         "Genauigkeit": fmt_pct(r["accuracy"], 0), "F1 G": fmt_num(r["f1_G"], 2),
         "F1 U": fmt_num(r["f1_U"], 2), "F1 S": fmt_num(r["f1_S"], 2),
         "Testfragen": fmt_num(r["n"], 0)}
        for i, r in enumerate(v.iter_rows(named=True))
    ])  # fmt: skip
    km, kp = kod["kappa_modelle"], kod["pruefung"]
    return write_table(
        "T7b", "klassifikation_text_tags", v.drop("params"), shown,
        "Einordnung je Frage aus Text + Tags (D35): Vergleich der Verfahren",
        f"Referenz: Konsens von Qwen3.5-9B und Phi-4 mit Tags (κ = {fmt_num(km['kappa'], 2)}, "
        f"{kod['konsens']} Fragen); Prüfung durch Ministral 3: κ = {fmt_num(kp['kappa'], 2)} "
        f"({'bestätigt' if kod['bestaetigt'] else 'nicht bestätigt'}). Eigene gesperrte "
        "Testmenge, jeder Kandidat einmal. „nur Text“ = gleiche neue Referenz, aber ohne Tags "
        "in der Eingabe. Macro-F1 ≥ 0,70 nötig für die Hauptmessung (D35); unter den "
        f"{int(sum(json.loads((d / 'konfusion.json').read_text())[v['kandidat'][0]][2]))} "
        + ("S-Testfragen traf kein Verfahren eine. " if (v["f1_S"] == 0).all()
           else "S-Testfragen. ")
        + "Die Variante aus AP10 (T7) bleibt bestehen.",
    )  # fmt: skip


def t7c() -> str:
    """Alle Fragen statt Stichprobe (D36): gezählte Fragen je Kategorie und Jahr."""
    f = P / "text_counts_all.csv"
    if not f.exists():
        return ""
    c = pl.read_csv(f).sort("year")
    rows, raw = [], []
    for y in c["year"].unique().sort():
        s = c.filter(pl.col("year") == y)
        val = {(r["messung"], r["label"]): r for r in s.iter_rows(named=True)}
        row = {"Jahr": str(y), "Fragen": fmt_num(s["n_year"][0], 0)}
        rec = {"year": y, "n_year": s["n_year"][0]}
        for m, mn in (("ap10", "AP10"), ("d35", "D35")):
            for lab in ("G", "U", "S"):
                r = val[(m, lab)]
                row[f"{lab} {mn}"] = f"{fmt_num(r['n'], 0)} ({fmt_pct(r['share'], 1)})"
                rec[f"{m}_{lab}_n"] = r["n"]
                rec[f"{m}_{lab}_share"] = r["share"]
            rec[f"{m}_U_share_adjusted"] = val[(m, "U")]["share_adjusted"]
        rows.append(row)
        raw.append(rec)
    rep = json.loads((R / "classify_all" / "wiedergabe.json").read_text())
    return write_table(
        "T7c", "alle_fragen", pl.DataFrame(raw), pl.DataFrame(rows),
        "Alle klassischen Fragen 2015–2026 nach Kategorie aus dem Fragetext (D36, gezählt)",
        "Beide Text-Klassifikatoren auf jede Frage angewendet (Gegenproben; Hauptmessung "
        "bleiben die Tag-Gruppen). G = Grundlagen, U = Umgebung, S = Sonstige; Werte gezählt, "
        "nicht hochgerechnet, ohne Korrektur. Der Fehler des Klassifikators (T7, T7b) bleibt. "
        f"Neu trainierte Modelle geben auf den 22.829 Stichprobenfragen "
        f"{fmt_pct(rep['ap10']['gleich'], 1)} (AP10) bzw. {fmt_pct(rep['d35']['gleich'], 1)} "
        "(D35) dieselben Labels wie im Stichprobenlauf.",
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
    """Antwortende als Teil des Antwortverhaltens (seit D34 ohne Expert:innen, Konzentration und
    Kontinuität über Jahre)."""
    ay = pl.read_csv(P / "answerers_yearly.csv")
    ag = pl.read_csv(P / "answerers_groups.csv").filter(pl.col("variante") == "runde2")
    years = (config.TREND_START, B, M, 2026)
    spec = [
        ("Antwortende (Konten mit ≥ 1 Antwort)", ay, "answerers", None, ("n", 0)),
        ("Antwortende je 100 Fragen", ay, "answerers_per_100q", None, ("n", 1)),
        ("Antwortende auf Grundlagenfragen", ag, "answerers", "G", ("n", 0)),
        ("Antwortende auf Umgebungsfragen", ag, "answerers", "U", ("n", 0)),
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
        "Antwortende (Antworten im 7-Tage-Fenster auf klassische Fragen)",
        "Konten, nicht Personen; Antworten ohne Konto nicht gezählt (D17). Je Oktober gezählt, "
        "keine Verfolgung einzelner Konten über Jahre (D34). Gruppen: Hauptauswertung. "
        "2026 nur Bestätigung.",
    )  # fmt: skip


def main() -> None:
    parts = [p for p in (f() for f in (t0, t1, t2, t3, t4, t5, t6, t7, t7b, t7c, t8, t9, t10)) if p]
    head = ("# Tabellen (AP13)\n\nErzeugt mit `scripts/13_tables.py`. Je Tabelle liegen in "
            "`tables/` CSV (ungerundet), Markdown und LaTeX (booktabs).\n\n")  # fmt: skip
    (config.TABLES_DIR / "tabellen.md").write_text(head + "\n\n".join(parts), encoding="utf-8")
    print(f"{len(list(config.TABLES_DIR.glob('*.tex')))} Tabellen nach {config.TABLES_DIR}")


if __name__ == "__main__":
    main()
