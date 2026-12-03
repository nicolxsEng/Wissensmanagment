"""AP13: results/kennzahlen.json (alle im Paper genannten Zahlen) und results/ergebnisse.md.

uv run python scripts/13_report.py

Liest nur Ausgaben der anderen Arbeitspakete (data/processed, results, coding). Die Texte in
ergebnisse.md beschreiben Veränderungen, ohne Ursachen zu behaupten (CLAUDE.md Regel 8).
"""

import json
from datetime import datetime

import polars as pl

from sov import config
from sov.agreement import kappa_ci
from sov.coding import read_sheet
from sov.pruefung import question_sample, stratified_tags
from sov.report import get, pct_change, put
from sov.tables import fmt_num, fmt_pct

NAMES_TT = {"setfit_tags": "SetFit", "setfit_ohne_tags": "SetFit", "tfidf_tags": "TF-IDF",
            "tag_regel": "Tag-Regel"}  # fmt: skip

P = config.PROCESSED_DIR
R = config.RESULTS_DIR
C = config.CODING_DIR
B, M = config.BASE_YEAR, config.MAIN_POST_YEAR
TF1_METRICS = {
    "n_questions": "fragen",
    "answers_per_q_mean": "antworten_je_frage",
    "unanswered_share": "unbeantwortet",
    "first_answer_median_h": "wartezeit_median_h",
    "answered_24h_share": "antwort_24h",
    "accepted_share": "akzeptiert",
    "body_len_median": "textlaenge_median",
    "ai_share": "ki_tag",
}


def csv(name: str) -> pl.DataFrame:
    return pl.read_csv(P / name)


def labels(path, idcol: str) -> dict:
    df = read_sheet(path)
    return dict(zip(df[idcol], df["kategorie"], strict=True))


def kappa(a: dict, b: dict, cats, ids=None) -> dict:
    ids = [i for i in (ids or a) if a.get(i) and b.get(i)]
    return kappa_ci([a[i] for i in ids], [b[i] for i in ids], list(cats))


def collect() -> dict:
    k: dict = {}
    put(k, "meta.erzeugt", datetime.now().isoformat(timespec="seconds"))
    put(k, "meta.hinweis", "Zahlen aus den Pipeline-Ausgaben; Anteile als Bruch (0–1), "
                           "Veränderungen in Prozent, Index 2022 = 100.")  # fmt: skip
    m = csv("metrics_yearly.csv")

    def mv(pop, metric, y):
        return m.filter((pl.col("population") == pop) & (pl.col("metric") == metric)
                        & (pl.col("year") == y))["value"].item()  # fmt: skip

    # Daten
    q = csv("metrics_yearly.csv").filter((pl.col("population") == "alle")
                                         & (pl.col("metric") == "n_questions"))  # fmt: skip
    put(k, "daten.fragen_gesamt", int(q["value"].sum()))
    for y in (2008, 2021, B, 2023, M, 2025, 2026):
        put(k, f"daten.fragen_{y}", int(mv("alle", "n_questions", y)))
    put(k, "daten.kandidaten_tags", config.N_TAGS_EXPECTED)
    nt = csv("new_types.csv").filter(pl.col("typ") != "klassisch")
    for y in config.CONFIRM_YEARS:
        put(k, f"daten.neue_typen_{y}", int(nt.filter(pl.col("year") == y)["n_questions"].sum()))

    # TF1 (und TF3: Textlänge, KI-Tag)
    ch = csv("changes.csv").filter(pl.col("population") == "klassisch")
    fit = csv("its_fit.csv").filter(pl.col("population") == "klassisch")
    for metric, key in TF1_METRICS.items():
        put(k, f"tf1.{key}.wert_{B}", mv("klassisch", metric, B))
        for y in (M, *config.CONFIRM_YEARS):
            r = ch.filter((pl.col("metric") == metric) & (pl.col("compare_year") == y))
            put(k, f"tf1.{key}.wert_{y}", r["compare_value"].item())
            put(k, f"tf1.{key}.veraenderung_{y}_pct", r["pct_change"].item())
            if r["cohens_h"].item() is not None:
                put(k, f"tf1.{key}.cohens_h_{y}", r["cohens_h"].item())
        for y in (2023, M):
            f = fit.filter((pl.col("metric") == metric) & (pl.col("year") == y))
            if f.height:
                put(k, f"tf1.{key}.abweichung_trend_{y}_pct", f["deviation_pct"].item())
                put(k, f"tf1.{key}.ausserhalb_pi_{y}", f["outside_pi"].item() or "nein")
    fit1 = csv("its_fit.csv").filter((pl.col("population") == "score_ge_1")
                                     & (pl.col("year") == M))  # fmt: skip
    for metric, key in TF1_METRICS.items():
        f = fit1.filter(pl.col("metric") == metric)
        if f.height:
            put(k, f"tf1.{key}.abweichung_trend_{M}_pct_score_ge_1", f["deviation_pct"].item())
    put(k, "tf1.fragen.veraenderung_2023_pct",
        pct_change(mv("alle", "n_questions", 2023), mv("alle", "n_questions", B)))  # fmt: skip

    # TF2: Einordnung und Prüfung
    tq, tp, tk = (labels(C / "tags" / f"llm_tags_{x}.csv", "tag")
                  for x in ("qwen", "phi", config.LLM_CHECKER))  # fmt: skip
    tq1, tp1 = (labels(C / "tags" / f"llm_tags_{x}_v1.csv", "tag") for x in ("qwen", "phi"))
    fq, fp, fk = (labels(C / "questions" / f"llm_fragen_{x}.csv", "code")
                  for x in ("qwen", "phi", config.LLM_CHECKER))  # fmt: skip
    groups = json.loads((P / "groups.json").read_text())
    ref_t = {t: g for g in ("G", "U") for t in groups[g]}
    lab = pl.read_csv(C / "questions" / "labels_600.csv")
    ref_q = dict(lab.select("code", "label").iter_rows())
    tag_sample = stratified_tags(groups, config.PRUEF_TAGS_N, config.SEED + 70)
    for key, res in {
        "kappa_tags_runde1": kappa(tq1, tp1, config.TAG_CATEGORIES),
        "kappa_tags_runde2": kappa(tq, tp, config.TAG_CATEGORIES),
        "kappa_fragen": kappa(fq, fp, config.QUESTION_CATEGORIES),
        "pruefung_kappa_tags": kappa(tk, ref_t, config.TAG_CATEGORIES, tag_sample),
        "pruefung_kappa_fragen": kappa(fk, ref_q, config.QUESTION_CATEGORIES, question_sample()),
    }.items():  # fmt: skip
        for f in ("kappa", "ci_low", "ci_high", "uebereinstimmung", "n"):
            put(k, f"kodierung.{key}.{f}", res[f])
    put(k, "kodierung.konsens_fragen", lab.height)
    for g in ("G", "U", "S"):
        put(k, f"kodierung.konsens_fragen_{g}", int((lab["label"] == g).sum()))
    put(k, "kodierung.menschliche_pruefung", False)

    # TF2: Gruppenvergleich
    gi = csv("group_index.csv").filter((pl.col("population") == "klassisch")
                                       & (pl.col("zaehlung") == "beide"))  # fmt: skip
    perm, loo, plac = csv("permutation.csv"), csv("leave_one_out.csv"), csv("placebo.csv")
    for v in ("runde2", "runde1", "kern", "pruef"):
        g = gi.filter(pl.col("variante") == v)
        if not g.height:
            continue
        pre = "tf2" if v == "runde2" else f"tf2.gegenprobe_{v}"

        def ix(grp, y, g=g):
            return g.filter((pl.col("gruppe") == grp) & (pl.col("year") == y))["index"].item()

        def ng(grp, y, g=g):
            return g.filter((pl.col("gruppe") == grp) & (pl.col("year") == y))["n_group"].item()

        for grp in ("G", "U"):
            put(k, f"{pre}.fragen_{grp.lower()}_{B}", ng(grp, B))
        for y in (2023, M, *config.CONFIRM_YEARS):
            for grp in ("G", "U"):
                put(k, f"{pre}.fragen_{grp.lower()}_{y}", ng(grp, y))
                put(
                    k,
                    f"{pre}.veraenderung_{grp.lower()}_{y}_pct",
                    pct_change(ng(grp, y), ng(grp, B)),
                )
            pr = perm.filter((pl.col("variante") == v) & (pl.col("year") == y)).row(0, named=True)
            put(k, f"{pre}.differenz_pp_{y}", pr["beobachtet_pp"])

        put(k, f"{pre}.tags_g", len(groups["G"]) if v == "runde2" else
            perm.filter(pl.col("variante") == v)["n_g"][0])  # fmt: skip
        put(k, f"{pre}.tags_u", len(groups["U"]) if v == "runde2" else
            perm.filter(pl.col("variante") == v)["n_u"][0])  # fmt: skip
        for y in (2023, M, *config.CONFIRM_YEARS):
            put(k, f"{pre}.index_g_{y}", ix("G", y))
            put(k, f"{pre}.index_u_{y}", ix("U", y))
            put(k, f"{pre}.abstand_{y}", ix("U", y) - ix("G", y))
            p = perm.filter((pl.col("variante") == v) & (pl.col("year") == y))
            put(k, f"{pre}.perm_p_{y}", p["p"].item())
            put(k, f"{pre}.perm_perzentil_{y}", p["perzentil"].item())
        lv = loo.filter(pl.col("variante") == v)
        put(k, f"{pre}.weglassen_min", lv["abstand"].min())
        put(k, f"{pre}.weglassen_min_tag", lv.sort("abstand")["ohne_tag"][0])
        put(k, f"{pre}.weglassen_max", lv["abstand"].max())
        put(k, f"{pre}.weglassen_max_tag", lv.sort("abstand")["ohne_tag"][-1])
        put(k, f"{pre}.weglassen_min_pp", lv["abstand_pp"].min())
        put(k, f"{pre}.weglassen_max_pp", lv["abstand_pp"].max())
        pp = plac.filter(pl.col("variante") == v).row(0, named=True)
        put(k, f"{pre}.placebo_abstand", pp["beobachtet"])
        put(k, f"{pre}.placebo_p", pp["p"])
        put(k, f"{pre}.placebo_pp", pp["beobachtet_pp"])
    sc = csv("group_index.csv").filter((pl.col("population") == "score_ge_1")
                                       & (pl.col("zaehlung") == "beide")
                                       & (pl.col("variante") == "runde2"))  # fmt: skip

    def nsc(grp, y):
        return sc.filter((pl.col("gruppe") == grp) & (pl.col("year") == y))["n_group"].item()

    for grp in ("G", "U"):
        put(k, f"tf2.score_ge_1.veraenderung_{grp.lower()}_{M}_pct",
            pct_change(nsc(grp, M), nsc(grp, B)))  # fmt: skip
    put(k, f"tf2.score_ge_1.differenz_pp_{M}",
        get(k, f"tf2.score_ge_1.veraenderung_u_{M}_pct")
        - get(k, f"tf2.score_ge_1.veraenderung_g_{M}_pct"))  # fmt: skip
    share = gi.filter(pl.col("variante") == "runde2")
    for grp in ("G", "U"):
        for y in (B, M):
            sel = share.filter((pl.col("gruppe") == grp) & (pl.col("year") == y))
            put(k, f"tf2.anteil_{grp.lower()}_{y}", sel["share"].item())
    its = csv("its_groups.csv").filter((pl.col("variante") == "runde2")
                                       & (pl.col("art") == "fortschreibung"))  # fmt: skip
    for grp in ("G", "U"):
        for y in (2023, M):
            r = its.filter((pl.col("gruppe") == grp) & (pl.col("year") == y)).row(0, named=True)
            put(k, f"tf2.abweichung_trend_{grp.lower()}_{y}_pct", r["deviation_pct"])
            put(k, f"tf2.ausserhalb_pi_{grp.lower()}_{y}", r["outside_pi"] or "nein")
    ts = csv("tag_shift.csv")
    for grp in ("G", "U"):
        s = ts.filter(pl.col("gruppe_runde2") == grp)["behalten"]
        put(k, f"tf2.behalten_median_{grp.lower()}", s.median())
        t = ts.filter(pl.col("gruppe_runde2") == grp)
        put(k, f"tf2.tag_veraenderung_median_{grp.lower()}_pct",
            ((t["n_2024"] / t["n_2022"] - 1) * 100).median())  # fmt: skip
        put(k, f"tf2.behalten_ueber_1_{grp.lower()}", float((s > 1).mean()))
    gm = csv("group_metrics.csv")
    for grp in ("G", "U"):
        for y in (B, M):
            r = gm.filter((pl.col("gruppe") == grp) & (pl.col("year") == y)).row(0, named=True)
            put(k, f"tf3.textlaenge_{grp.lower()}_{y}", r["body_len_median"])
            put(k, f"tf2.geschlossen_{grp.lower()}_{y}", r["closed_share"])

    # TF2: Text statt Tags (AP10)
    v = pl.read_csv(R / "classify" / "vergleich.csv").sort("macro_f1", descending=True)
    best = v.row(0, named=True)
    put(k, "tf2.text.gewinner", best["kandidat"])
    for f in ("macro_f1", "ci_low", "ci_high", "accuracy", "n"):
        put(k, f"tf2.text.{f}", best[f])
    tg = csv("text_group_shares_adjusted.csv")  # Stichprobe (2.000 je Jahr), bleibt dokumentiert
    for y in (2021, B, 2023, M):
        for lab_ in ("G", "U"):
            r = tg.filter((pl.col("year") == y) & (pl.col("label") == lab_)).row(0, named=True)
            sp = f"tf2.text.stichprobe.{{}}_{lab_.lower()}_{y}"
            put(k, sp.format("anteil"), r["share"])
            put(k, sp.format("anteil") + "_korrigiert", r["share_adjusted"])
            put(k, sp.format("fragen") + "_hochgerechnet",
                r["share_adjusted"] * mv("klassisch", "n_questions", y))  # fmt: skip
    for lab_ in ("g", "u"):
        put(k, f"tf2.text.stichprobe.veraenderung_{lab_}_{M}_pct_hochgerechnet",
            pct_change(get(k, f"tf2.text.stichprobe.fragen_{lab_}_{M}_hochgerechnet"),
                       get(k, f"tf2.text.stichprobe.fragen_{lab_}_{B}_hochgerechnet")))  # fmt: skip

    # TF2: alle Fragen statt Stichprobe (D36): gezählt, AP10 zusätzlich korrigiert
    ca = csv("text_counts_all.csv")
    rep = json.loads((R / "classify_all" / "wiedergabe.json").read_text())

    def cnt(mess, y, lab_):
        return ca.filter((pl.col("messung") == mess) & (pl.col("year") == y)
                         & (pl.col("label") == lab_)).row(0, named=True)  # fmt: skip

    for pre, mess in (("tf2.text", "ap10"), ("tf2.text_tags", "d35")):
        put(k, f"{pre}.wiedergabe_gleich", rep[mess]["gleich"])
        put(k, f"{pre}.fragen_alle", int(ca.filter(pl.col("messung") == mess)["n"].sum()))
        for y in (2021, B, 2023, M):
            for lab_ in ("G", "U", "S"):
                r = cnt(mess, y, lab_)
                put(k, f"{pre}.anteil_{lab_.lower()}_{y}", r["share"])
                put(k, f"{pre}.fragen_{lab_.lower()}_{y}_gezaehlt", r["n"])
                if r["share_adjusted"] is not None:
                    put(k, f"{pre}.anteil_{lab_.lower()}_{y}_korrigiert", r["share_adjusted"])
                    put(k, f"{pre}.fragen_{lab_.lower()}_{y}_korrigiert", r["n_adjusted"])
        arten = ("gezaehlt", "korrigiert") if mess == "ap10" else ("gezaehlt",)
        for art in arten:
            for lab_ in ("g", "u"):
                put(k, f"{pre}.veraenderung_{lab_}_{M}_pct_{art}",
                    pct_change(get(k, f"{pre}.fragen_{lab_}_{M}_{art}"),
                               get(k, f"{pre}.fragen_{lab_}_{B}_{art}")))  # fmt: skip
            put(k, f"{pre}.differenz_pp_{M}_{art}",
                get(k, f"{pre}.veraenderung_u_{M}_pct_{art}")
                - get(k, f"{pre}.veraenderung_g_{M}_pct_{art}"))  # fmt: skip

    # TF2: Text + Tags je Frage (D35), falls vorhanden
    dt = R / "classify_tags"
    if (dt / "vergleich.csv").exists() and (P / "text_tags_group_shares.csv").exists():
        kod = json.loads((dt / "kodierung.json").read_text())
        vt = pl.read_csv(dt / "vergleich.csv").sort("macro_f1", descending=True)
        bt = vt.row(0, named=True)
        put(k, "tf2.text_tags.kappa_modelle", kod["kappa_modelle"]["kappa"])
        put(k, "tf2.text_tags.pruefung_kappa", kod["pruefung"]["kappa"])
        put(k, "tf2.text_tags.bestaetigt", kod["bestaetigt"])
        put(k, "tf2.text_tags.konsens", kod["konsens"])
        put(k, "tf2.text_tags.gewinner", bt["kandidat"])
        for f in ("macro_f1", "ci_low", "ci_high", "accuracy", "n"):
            put(k, f"tf2.text_tags.{f}", bt[f])
        conf = json.loads((dt / "konfusion.json").read_text())[bt["kandidat"]]
        gu = [row[:2] for row in conf[:2]]  # G/U ohne S, wie AP10
        f1s = [2 * gu[i][i] / (2 * gu[i][i] + (gu[1 - i][i]) + (gu[i][1 - i]))
               for i in range(2)]  # fmt: skip
        put(k, "tf2.text_tags.macro_f1_nur_gu", sum(f1s) / 2)
        put(k, "tf2.text_tags.n_s_test", sum(conf[2]))
        put(k, "tf2.text_tags.mit_tags", bool(bt["mit_tags"]))
        put(k, "tf2.text_tags.hauptmessung",
            bool(kod["bestaetigt"] and bt["macro_f1"] >= config.MACRO_F1_MIN))  # fmt: skip
        tt = csv("text_tags_group_shares.csv")  # Stichprobe, bleibt dokumentiert
        korr = tt["share_adjusted"].null_count() == 0  # Forman nur, wenn bestimmt (D35-Nachtrag)
        col = "share_adjusted" if korr else "share"
        put(k, "tf2.text_tags.anteilsart", "korrigiert" if korr else "roh")
        sp = "tf2.text_tags.stichprobe"
        for y in (B, 2023, M):
            for lab_ in ("G", "U", "S"):
                r = tt.filter((pl.col("year") == y) & (pl.col("label") == lab_)).row(0, named=True)
                put(k, f"{sp}.anteil_{lab_.lower()}_{y}", r[col])
                put(k, f"{sp}.fragen_{lab_.lower()}_{y}_hochgerechnet",
                    r[col] * mv("klassisch", "n_questions", y))  # fmt: skip
        for lab_ in ("g", "u"):
            put(k, f"{sp}.veraenderung_{lab_}_{M}_pct_hochgerechnet",
                pct_change(get(k, f"{sp}.fragen_{lab_}_{M}_hochgerechnet"),
                           get(k, f"{sp}.fragen_{lab_}_{B}_hochgerechnet")))  # fmt: skip
        put(k, f"{sp}.differenz_pp_{M}_hochgerechnet",
            get(k, f"{sp}.veraenderung_u_{M}_pct_hochgerechnet")
            - get(k, f"{sp}.veraenderung_g_{M}_pct_hochgerechnet"))  # fmt: skip

    # TF2 neu (D39, AP19–AP23): Einordnung je Frage aus Text + Tags, korrigiert je Zeitraum
    t2 = config.TF2_DIR
    if (t2 / "zaehlung.json").exists() and (t2 / "gegenproben.json").exists():
        pa = json.loads((t2 / "panel.json").read_text(encoding="utf-8"))
        fe = json.loads((t2 / "fehler.json").read_text(encoding="utf-8"))
        sel = json.loads((t2 / "auswahl.json").read_text(encoding="utf-8"))
        za = json.loads((t2 / "zaehlung.json").read_text(encoding="utf-8"))
        gp = json.loads((t2 / "gegenproben.json").read_text(encoding="utf-8"))
        an = json.loads((t2 / "anwendung.json").read_text(encoding="utf-8"))
        vt = pl.read_csv(t2 / "vergleich.csv")
        h = "tf2.haupt"
        put(k, f"{h}.hauptmessung", bool(fe["hauptmessung"]))
        put(k, f"{h}.rolle", fe["rolle"])
        put(k, f"{h}.fragen_panel", pa["n"])
        put(k, f"{h}.ungueltig_panel", sum(pa["ungueltig"].values()))
        for key in ("fleiss_kappa", "krippendorff_alpha", "gwet_ac1"):
            put(k, f"{h}.panel.{key}", pa["panel"][key])
        put(k, f"{h}.panel.grenzfaelle_anteil", pa["sicherheit"]["2:1"] / pa["n"])
        put(k, f"{h}.panel.ohne_mehrheit", pa["sicherheit"]["keine"])
        ka = pa["kriterium_a"]
        for key in ("kappa", "ci_low", "ci_high", "n", "uebereinstimmung", "erfuellt"):
            put(k, f"{h}.kriterium_a.{key}", ka[key])
        for x, lab_ in (("3:0", "einstimmig"), ("2:1", "grenzfall")):
            kx = pa["kappa_viertes_je_sicherheit"].get(x)
            if kx:
                put(k, f"{h}.kriterium_a.kappa_{lab_}", kx["kappa"])
        win = sel["gewinner"]
        put(k, f"{h}.verfahren", win)
        put(k, f"{h}.cv_macro_f1", sel["cv_macro_f1"][win])
        wr = vt.filter(pl.col("kandidat") == win).row(0, named=True)
        for key in ("macro_f1", "ci_low", "ci_high", "accuracy", "n", "f1_G", "f1_U", "f1_S"):
            put(k, f"{h}.kriterium_b.{key}", wr[key])
        put(k, f"{h}.kriterium_b.erfuellt", bool(fe["kriterium_b"]["erfuellt"]))
        b = fe["je_kandidat"][win]
        put(k, f"{h}.abweichung.alle", b["gesamt"]["anteil"])
        for grp in ("zeitraum", "sicherheit", "sicher"):
            for r in b[grp]:
                g = {"3:0": "einstimmig", "2:1": "grenzfall"}.get(r["gruppe"], r["gruppe"])
                put(k, f"{h}.abweichung.{g.replace('–', '_')}", r["anteil"])
        put(k, f"{h}.unsicher_mehr_abweichungen", bool(fe["unsicher_mehr_abweichungen"]))
        put(k, f"{h}.fragen_alle", za["fragen_gesamt"])
        put(k, f"{h}.wiedergabe_gleich", an["wiedergabe"]["labels_gleich"]
            / an["wiedergabe"]["fragen"])  # fmt: skip
        for y in (config.PLACEBO_BASE_YEAR, config.PLACEBO_COMPARE_YEAR, B, 2023, M, 2026):
            jy = za["je_jahr"][str(y)]
            for lab_ in ("g", "u", "s"):
                put(k, f"{h}.anteil_{lab_}_{y}", jy[f"anteil_{lab_}"])
                put(k, f"{h}.anteil_{lab_}_{y}_gezaehlt", jy[f"anteil_{lab_}_gezaehlt"])
                put(k, f"{h}.fragen_{lab_}_{y}", jy[f"fragen_{lab_}"])
        for pre, pair in (("", za["haupt"]), ("placebo_", za["placebo"])):
            for m in ("veraenderung_g_pct", "veraenderung_u_pct", "veraenderung_s_pct",
                      "differenz_pp", "anteil_u_gu_von", "anteil_u_gu_bis"):  # fmt: skip
                for art in ("korrigiert", "ci_low", "ci_high", "gezaehlt", "forman"):
                    put(k, f"{h}.{pre}{m}_{art}", pair[m][art])
        tr = za["fortschreibung"]["anteil_u_gu"][str(M)]
        put(k, f"{h}.trend_anteil_u_gu_{M}_abweichung_pct", tr["deviation_pct"])
        put(k, f"{h}.trend_anteil_u_gu_{M}_ausserhalb", tr["outside_pi"] or "innerhalb")
        for name in ("fragen_g", "fragen_u"):
            tr = za["fortschreibung"][name][str(M)]
            put(k, f"{h}.trend_{name}_{M}_abweichung_pct", tr["deviation_pct"])
            put(k, f"{h}.trend_{name}_{M}_ausserhalb", tr["outside_pi"] or "innerhalb")
        for art in ("tags", "laenge"):
            for pk in ("haupt", "placebo"):
                for teil in ("gesamt", "zwischen", "innerhalb"):
                    put(k, f"{h}.zerlegung_{art}.{pk}.{teil}_pp", gp[f"zerlegung_{art}"][pk][teil])
        for key in ("ohne_unsicher", "score_ge_1", "ohne_ki", "alle_gezaehlt"):
            put(k, f"{h}.gegenprobe.{key}.differenz_pp", gp[key]["differenz_pp"])
        put(k, f"{h}.gegenprobe.ohne_unsicher.gueltig", bool(gp["ohne_unsicher"]["gueltig"]))

    # TF3: Themen
    th = pl.read_csv(R / "topics" / "themen_bertopic.csv").sort("diff")
    put(k, "tf3.themen.anzahl", th.height)
    put(k, "tf3.themen.bestaetigt", int(th["bestanden"].sum()))
    for side, r in (("groesster_rueckgang", th.row(0, named=True)),
                    ("groesster_zuwachs", th.row(-1, named=True))):  # fmt: skip
        put(k, f"tf3.themen.{side}.code", r["code"])
        put(k, f"tf3.themen.{side}.name", r["name"])
        put(k, f"tf3.themen.{side}.pp", 100 * r["diff"])
        put(k, f"tf3.themen.{side}.bestaetigt", bool(r["bestanden"]))

    # Antwortende (AP14; seit D34 nur als Teil des Antwortverhaltens)
    ay = csv("answerers_yearly.csv")
    ag = csv("answerers_groups.csv").filter(pl.col("variante") == "runde2")

    def av(metric, y):
        return ay.filter((pl.col("metric") == metric) & (pl.col("year") == y))["value"].item()

    for metric in ("answerers", "answerers_per_100q"):
        put(k, f"antwortende.{metric}_{B}", av(metric, B))
        put(k, f"antwortende.{metric}_{M}", av(metric, M))
        put(k, f"antwortende.{metric}_veraenderung_pct", pct_change(av(metric, M), av(metric, B)))

    def gv(grp, y):
        return ag.filter((pl.col("metric") == "answerers") & (pl.col("gruppe") == grp)
                         & (pl.col("year") == y))["value"].item()  # fmt: skip

    for grp in ("G", "U"):
        put(k, f"antwortende.answerers_{grp.lower()}_{B}", gv(grp, B))
        put(k, f"antwortende.answerers_{grp.lower()}_{M}", gv(grp, M))
        put(k, f"antwortende.answerers_{grp.lower()}_veraenderung_pct",
            pct_change(gv(grp, M), gv(grp, B)))  # fmt: skip
    return k


def tf2_new_lines(k: dict, n, p) -> list[str]:
    """TF2 neu (D39–D42): Messung, Kriterien, Ergebnis und Gegenproben als Spiegelpunkte."""
    h = "tf2.haupt"
    if "haupt" not in k.get("tf2", {}):
        return [
            "- **Stand der Messung (D39):** TF2 wird als Einordnung je Frage aus Text + Tags "
            "neu gemessen (AP17–AP24, `docs/methode_tf2.md`). Bis dahin ist keine Messung die "
            "Hauptmessung: Tag-Gruppen, Fragetext (AP10, auch Abbildung F25) und Text + Tags "
            "(D35) sind Gegenproben."
        ]
    haupt = get(k, f"{h}.hauptmessung")
    ok = {True: "erfüllt", False: "verfehlt"}
    where = {"darunter": "unterhalb", "darüber": "oberhalb", "innerhalb": "innerhalb"}
    verfahren = {"tfidf": "TF-IDF + logistische Regression", "setfit": "SetFit",
                 "deberta": "DeBERTa-v3-base"}[get(k, f"{h}.verfahren")]  # fmt: skip

    def ci(key, d=1):
        return f"[{n(f'{h}.{key}_ci_low', d, True)}; {n(f'{h}.{key}_ci_high', d, True)}]"

    role = ("Hauptmessung für TF2 (Kriterien (a) und (b) erfüllt); Tag-Gruppen und Fragetext "
            "(AP10) sind Gegenproben" if haupt else "keine Hauptmessung (Kriterium verfehlt, "
            "D39 Regel 8); alle Wege stehen gleichrangig nebeneinander")  # fmt: skip
    return [
        f"- **Neue Messung je Frage aus Text + Tags (D39–D42):** {role}. "
        f"{n(f'{h}.fragen_panel', 0)} Zufallsfragen 2015–2026 ordnen drei lokale "
        "Sprachmodelle (Qwen3.5 9B, Phi-4 14B, Ministral 3 14B) mit Titel, Text, Code und Tags "
        f"ein; die Mehrheit ist die Referenz (Fleiss-κ {n(f'{h}.panel.fleiss_kappa', 2)}; "
        f"{p(f'{h}.panel.grenzfaelle_anteil', 0)} Grenzfälle 2:1, "
        f"{n(f'{h}.panel.ohne_mehrheit', 0)} ohne Mehrheit). **Kriterium (a):** Ein viertes "
        "Modell eines anderen Entwicklers (Gemma 4 12B) stimmt mit der Mehrheit überein, κ = "
        f"{n(f'{h}.kriterium_a.kappa', 2)} [{n(f'{h}.kriterium_a.ci_low', 2)}; "
        f"{n(f'{h}.kriterium_a.ci_high', 2)}] (Schwelle 0,61: "
        f"{ok[get(k, f'{h}.kriterium_a.erfuellt')]}); bei einstimmigen Fragen κ = "
        f"{n(f'{h}.kriterium_a.kappa_einstimmig', 2)}, bei Grenzfällen "
        f"{n(f'{h}.kriterium_a.kappa_grenzfall', 2)}. **Kriterium (b):** {verfahren} (in der "
        f"Kreuzvalidierung gewählt, Macro-F1 {n(f'{h}.cv_macro_f1', 2)}) erreicht auf der "
        f"gesperrten Prüfmenge Macro-F1 {n(f'{h}.kriterium_b.macro_f1', 2)} "
        f"[{n(f'{h}.kriterium_b.ci_low', 2)}; {n(f'{h}.kriterium_b.ci_high', 2)}] (n = "
        f"{n(f'{h}.kriterium_b.n', 0)}, Schwelle 0,70: "
        f"{ok[get(k, f'{h}.kriterium_b.erfuellt')]}). Abweichung vom Modellpanel "
        f"{p(f'{h}.abweichung.alle', 0)}, bei einstimmigen Fragen "
        f"{p(f'{h}.abweichung.einstimmig', 0)}, bei Grenzfällen "
        f"{p(f'{h}.abweichung.grenzfall', 0)}; 2015–2022 {p(f'{h}.abweichung.2015_2022', 0)}, "
        f"2023–2024 {p(f'{h}.abweichung.2023_2024', 0)}, deshalb wird je Zeitraum korrigiert "
        "(T11, T12, F29).",
        f"- **Ergebnis {B} → {M} (neue Messung):** alle {n(f'{h}.fragen_alle', 0)} klassischen "
        "Fragen 2015–2026 eingeordnet, je Zeitraum mit den Prüffragen korrigiert (95-%-Intervall "
        f"aus dem Bootstrap). Grundlagenfragen {n(f'{h}.veraenderung_g_pct_korrigiert', 1, True)}"
        f" % {ci('veraenderung_g_pct')}, Umgebungsfragen "
        f"{n(f'{h}.veraenderung_u_pct_korrigiert', 1, True)} % {ci('veraenderung_u_pct')}; "
        f"Umgebungsfragen gehen um **{n(f'{h}.differenz_pp_korrigiert', 1)} Prozentpunkte** "
        f"{ci('differenz_pp')} weniger stark zurück (Differenz U − G). Anteil Umgebung an "
        "Grundlagen + Umgebung "
        f"{p(f'{h}.anteil_u_gu_von_korrigiert', 1)} → {p(f'{h}.anteil_u_gu_bis_korrigiert', 1)}. "
        f"Ohne Korrektur (gezählt) {n(f'{h}.differenz_pp_gezaehlt', 1, True)} Pp., mit der "
        f"Korrektur nach Forman {n(f'{h}.differenz_pp_forman', 1, True)} Pp. Placebo "
        f"{config.PLACEBO_BASE_YEAR} → {config.PLACEBO_COMPARE_YEAR}: "
        f"{n(f'{h}.placebo_differenz_pp_korrigiert', 1, True)} Pp. {ci('placebo_differenz_pp')} "
        "(das Intervall ist eng, weil beide Jahre im selben Zeitraum liegen und denselben "
        "Korrekturterm haben; es enthält keine Unterschiede der Abweichung zwischen den beiden "
        f"Jahren). Der Anteil Umgebung an G + U weicht {M} um "
        f"{n(f'{h}.trend_anteil_u_gu_{M}_abweichung_pct', 1, True)} % von der Fortschreibung "
        f"des Trends 2015–2022 ab ({where[get(k, f'{h}.trend_anteil_u_gu_{M}_ausserhalb')]} des "
        "Vorhersageintervalls, das die Unsicherheit der Korrektur nicht enthält) (F25–F27, T13).",
        f"- **Gegenproben der neuen Messung (Differenz U − G in Pp., gezählt):** alle Fragen "
        f"{n(f'{h}.gegenprobe.alle_gezaehlt.differenz_pp', 1, True)}, nur Score ≥ 1 "
        f"{n(f'{h}.gegenprobe.score_ge_1.differenz_pp', 1, True)}, ohne KI-Bezug "
        f"{n(f'{h}.gegenprobe.ohne_ki.differenz_pp', 1, True)}, ohne die unsicheren 10 % "
        f"{n(f'{h}.gegenprobe.ohne_unsicher.differenz_pp', 1, True)}"
        + (
            ""
            if get(k, f"{h}.gegenprobe.ohne_unsicher.gueltig")
            else " (nur Hinweis: unsichere Fragen weichen auf der Prüfmenge nicht nachweislich "
            "häufiger ab, D39 Regel 10)"
        )
        + f". Zerlegung des Anteils Umgebung an allen Fragen ({B} → {M}: "
        f"{n(f'{h}.zerlegung_tags.haupt.gesamt_pp', 1, True)} Pp.): "
        f"{n(f'{h}.zerlegung_tags.haupt.zwischen_pp', 1, True)} Pp. aus der veränderten "
        "Verteilung auf die Tags, "
        f"{n(f'{h}.zerlegung_tags.haupt.innerhalb_pp', 1, True)} Pp. innerhalb der Tags; nach "
        f"Textlänge {n(f'{h}.zerlegung_laenge.haupt.zwischen_pp', 1, True)} bzw. "
        f"{n(f'{h}.zerlegung_laenge.haupt.innerhalb_pp', 1, True)} Pp. Wiedergabe: "
        f"{p(f'{h}.wiedergabe_gleich', 1)} der Fragen erhalten beim erneuten Einordnen "
        "dasselbe Label (F29, F30).",
        "- **Bisherige Wege, unverändert als Gegenproben (D39):** Tag-Gruppen (AP07), Fragetext "
        "(AP10) und Text + Tags (D35) zeigen dieselbe Richtung; Differenz U − G "
        f"{B} → {M}: Tags {n(f'tf2.differenz_pp_{M}', 1, True)} Pp., Fragetext gezählt "
        f"{n(f'tf2.text.differenz_pp_{M}_gezaehlt', 1, True)} Pp., D35 gezählt "
        f"{n(f'tf2.text_tags.differenz_pp_{M}_gezaehlt', 1, True)} Pp. Die folgenden Punkte "
        "beschreiben diese Wege.",
    ]


def report(k: dict) -> str:
    def n(key, d=1, sign=False):
        return fmt_num(get(k, key), d, sign)

    def p(key, d=1):
        return fmt_pct(get(k, key), d)

    t1 = "tf1"
    where = {"darunter": "unterhalb", "darüber": "oberhalb", "nein": "innerhalb"}

    def pi(key):
        return where[get(k, key)]

    four = ("unbeantwortet", "antwort_24h", "akzeptiert", "wartezeit_median_h")
    n_out = sum(get(k, f"{t1}.{x}.ausserhalb_pi_{M}") != "nein" for x in four)
    same = all(
        (get(k, f"{t1}.{x}.abweichung_trend_{M}_pct") > 0)
        == (get(k, f"{t1}.{x}.abweichung_trend_{M}_pct_score_ge_1") > 0)
        for x in four
    )
    out_txt = ("Alle vier weichen" if n_out == 4 else f"{n_out} von 4 weichen") + (
        f" {M} außerhalb des Vorhersageintervalls vom Trend ab (F03, F04, T3); die Gegenprobe "
        f"Score ≥ 1 zeigt {'dieselbe' if same else 'nicht überall dieselbe'} Richtung (F05)."
    )
    q23, q24 = pi(f"{t1}.fragen.ausserhalb_pi_2023"), pi(f"{t1}.fragen.ausserhalb_pi_{M}")
    q_pi = f"jeweils {q23}" if q23 == q24 else f"{q23} bzw. {q24}"
    late_max = max(get(k, f"tf2.veraenderung_{g}_{y}_pct") for g in "gu"
                   for y in config.CONFIRM_YEARS)  # fmt: skip
    variants = ("runde1", "kern", "pruef")
    same_sign = all(get(k, f"tf2.gegenprobe_{v}.abstand_{M}") > 0 for v in variants)
    kappas = [get(k, f"kodierung.{x}.kappa") for x in ("kappa_tags_runde2", "kappa_fragen")]
    lines = [
        "# Ergebnisse (Kurzfassung, AP13)",
        "",
        f"Erzeugt: {datetime.now():%d.%m.%Y %H:%M} aus `results/kennzahlen.json`. Beschreibend: "
        "Veränderungen und Abweichungen vom Trend, keine Ursachen. Hauptvergleich "
        f"{B} → {M}; 2025/2026 nur Bestätigung (kleine Fallzahlen).",
        "",
        "## Datenbasis",
        "",
        f"- {n('daten.fragen_gesamt', 0)} Fragen aus 19 Oktober-Monaten 2008–2026; Oktober "
        f"{B}: {n(f'daten.fragen_{B}', 0)}, {M}: {n(f'daten.fragen_{M}', 0)}, 2026: "
        f"{n('daten.fragen_2026', 0)}. Neue Fragetypen: {n('daten.neue_typen_2025', 0)} (2025), "
        f"{n('daten.neue_typen_2026', 0)} (2026), getrennt berichtet (T9). Datenprüfung: "
        "`results/checks.md`.",
        "",
        "## TF1 Umfang und Antwortverhalten",
        "",
        f"- **Fragen:** {B} → 2023 {n(f'{t1}.fragen.veraenderung_2023_pct', 1, True)} %, → {M} "
        f"{n(f'{t1}.fragen.veraenderung_{M}_pct', 1, True)} %; Abweichung vom Trend 2015–2022 "
        f"{n(f'{t1}.fragen.abweichung_trend_2023_pct', 1, True)} % (2023) bzw. "
        f"{n(f'{t1}.fragen.abweichung_trend_{M}_pct', 1, True)} % ({M}), "
        f"{q_pi} des Vorhersageintervalls (F01, F02, T2, T3).",
        f"- **Antwortverhalten {B} → {M}:** unbeantwortet {p(f'{t1}.unbeantwortet.wert_{B}')} → "
        f"{p(f'{t1}.unbeantwortet.wert_{M}')}; Antwort in 24 h "
        f"{p(f'{t1}.antwort_24h.wert_{B}')} → {p(f'{t1}.antwort_24h.wert_{M}')}; akzeptierte "
        f"Antwort {p(f'{t1}.akzeptiert.wert_{B}')} → {p(f'{t1}.akzeptiert.wert_{M}')}; Median "
        f"der Wartezeit {n(f'{t1}.wartezeit_median_h.wert_{B}')} → "
        f"{n(f'{t1}.wartezeit_median_h.wert_{M}')} h. " + out_txt,
        f"- **Antwortende:** {n(f'antwortende.answerers_{B}', 0)} → "
        f"{n(f'antwortende.answerers_{M}', 0)} Konten mit mindestens einer Antwort "
        f"({n('antwortende.answerers_veraenderung_pct', 1, True)} %); je 100 Fragen "
        f"{n(f'antwortende.answerers_per_100q_{B}')} → {n(f'antwortende.answerers_per_100q_{M}')}"
        " (F07, T10). Gezählt je Oktober, ohne Verfolgung einzelner Konten über Jahre.",
        "",
        "## TF2 Grundlagen und Umgebung",
        "",
        *tf2_new_lines(k, n, p),
        f"- **Gruppen:** {n('tf2.tags_g', 0)} Grundlagen- und {n('tf2.tags_u', 0)} "
        "Umgebungs-Tags, die beide Kodiermodelle gleich einordneten (κ = "
        f"{n('kodierung.kappa_tags_runde2.kappa', 2)}, Kriterium 0,61 nicht erfüllt); ein "
        f"drittes Modell stützte die Gruppen (κ = {n('kodierung.pruefung_kappa_tags.kappa', 2)}"
        "); keine menschliche Prüfung (T4, T5).",
        f"- **Beide Gruppen schrumpfen:** Fragen mit Grundlagen-Tag "
        f"{n(f'tf2.fragen_g_{B}', 0)} → {n(f'tf2.fragen_g_{M}', 0)} "
        f"({n(f'tf2.veraenderung_g_{M}_pct', 1, True)} %), mit Umgebungs-Tag "
        f"{n(f'tf2.fragen_u_{B}', 0)} → {n(f'tf2.fragen_u_{M}', 0)} "
        f"({n(f'tf2.veraenderung_u_{M}_pct', 1, True)} %); alle Fragen "
        f"{n(f'{t1}.fragen.veraenderung_{M}_pct', 1, True)} %. Umgebungsfragen gehen um "
        f"**{n(f'tf2.differenz_pp_{M}', 1)} Prozentpunkte** weniger stark zurück; ihr "
        f"Anteil an allen Fragen steigt dadurch von {p(f'tf2.anteil_u_{B}')} auf "
        f"{p(f'tf2.anteil_u_{M}')}, der der Grundlagenfragen sinkt von {p(f'tf2.anteil_g_{B}')} "
        f"auf {p(f'tf2.anteil_g_{M}')} (F08, T6).",
        f"- **Einordnung der Differenz:** Zufallsgruppen gleicher Größe erreichen sie nur selten "
        f"(p = {n(f'tf2.perm_p_{M}', 3)}); ohne einzelne Tags "
        f"{n('tf2.weglassen_min_pp', 1, True)} (ohne {get(k, 'tf2.weglassen_min_tag')}) bis "
        f"{n('tf2.weglassen_max_pp', 1, True)} Pp.; Placebo 2019 → 2021 "
        f"{n('tf2.placebo_pp', 1, True)} Pp. (p = {n('tf2.placebo_p', 2)}). 2025/2026 "
        f"schrumpfen beide Gruppen um {fmt_num(-late_max, 0)} % oder mehr, die Differenz wird "
        f"klein "
        f"({n('tf2.differenz_pp_2025', 1, True)} bzw. {n('tf2.differenz_pp_2026', 1, True)} Pp.) "
        "(F10, F13).",
        f"- **Gegenproben (Differenz in Pp.):** Runde 1 "
        f"{n(f'tf2.gegenprobe_runde1.differenz_pp_{M}', 1, True)}, Kern "
        f"{n(f'tf2.gegenprobe_kern.differenz_pp_{M}', 1, True)}, von der Prüfinstanz gleich "
        f"eingeordnete Tags {n(f'tf2.gegenprobe_pruef.differenz_pp_{M}', 1, True)}; nur Fragen "
        f"mit Score ≥ 1 "
        f"deutlich kleiner ({n(f'tf2.score_ge_1.differenz_pp_{M}', 1, True)}) – Richtung "
        + (
            "in allen Varianten gleich (T6)."
            if same_sign
            else "nicht in allen Varianten gleich (T6)."
        ),
        f"- **Abweichung vom Trend {M}:** Grundlagen "
        f"{n(f'tf2.abweichung_trend_g_{M}_pct', 1, True)} % ({pi(f'tf2.ausserhalb_pi_g_{M}')} "
        f"des Intervalls), Umgebung {n(f'tf2.abweichung_trend_u_{M}_pct', 1, True)} % "
        f"({pi(f'tf2.ausserhalb_pi_u_{M}')}). "
        f"Veränderung je Tag (Median): G {n('tf2.tag_veraenderung_median_g_pct', 0, True)} %, U "
        f"{n('tf2.tag_veraenderung_median_u_pct', 0, True)} % (F11, F12).",
        f"- **Ohne Tags (Fragetexte, AP10):** Klassifikator {get(k, 'tf2.text.gewinner')} mit "
        f"Macro-F1 {n('tf2.text.macro_f1', 2)} [{n('tf2.text.ci_low', 2)}; "
        f"{n('tf2.text.ci_high', 2)}] gegen den Modellkonsens; Genauigkeit "
        f"{p('tf2.text.accuracy', 0)} = Übereinstimmung mit dem Modellkonsens bei "
        "eindeutigen Fragen, Grenzfälle wurden nicht geprüft. Auf **alle "
        f"{n('tf2.text.fragen_alle', 0)} klassischen Fragen** 2015–2026 angewendet (D36, gezählt "
        f"statt hochgerechnet): Anteil Umgebung {p(f'tf2.text.anteil_u_{B}', 0)} ({B}) → "
        f"{p(f'tf2.text.anteil_u_{M}', 0)} ({M}), korrigiert "
        f"{p(f'tf2.text.anteil_u_{B}_korrigiert', 0)} → "
        f"{p(f'tf2.text.anteil_u_{M}_korrigiert', 0)}; "
        f"Grundlagen {n(f'tf2.text.fragen_g_{B}_gezaehlt', 0)} → "
        f"{n(f'tf2.text.fragen_g_{M}_gezaehlt', 0)} "
        f"({n(f'tf2.text.veraenderung_g_{M}_pct_gezaehlt', 0, True)} %, korrigiert "
        f"{n(f'tf2.text.veraenderung_g_{M}_pct_korrigiert', 0, True)} %), Umgebung "
        f"{n(f'tf2.text.fragen_u_{B}_gezaehlt', 0)} → {n(f'tf2.text.fragen_u_{M}_gezaehlt', 0)} "
        f"({n(f'tf2.text.veraenderung_u_{M}_pct_gezaehlt', 0, True)} %, korrigiert "
        f"{n(f'tf2.text.veraenderung_u_{M}_pct_korrigiert', 0, True)} %). Die Abweichung "
        "des Klassifikators bleibt; die neu trainierten Modelle vergeben auf den Stichprobenfragen "
        f"zu {p('tf2.text.wiedergabe_gleich', 1)} dasselbe Label wie im Stichprobenlauf. "
        f"Text und Tags messen nicht dasselbe (Umgebung {p(f'tf2.text.anteil_u_{B}', 0)} gegen "
        f"{p(f'tf2.anteil_u_{B}', 0)} der Fragen {B}), zeigen aber dieselbe "
        "Richtung (F14, F15, T7, T7c). **Sonstige** (keine konkrete Problemlösungsfrage) ist "
        "eng definiert; der Klassifikator vergibt S noch seltener als die Sprachmodelle, "
        f"weil er S aus nur {n('kodierung.konsens_fragen_S', 0)} Beispielen lernte. "
        "Gezählte S-Anteile sind deshalb zu niedrig.",
        f"- **Antwortende je Gruppe:** auf Grundlagenfragen "
        f"{n(f'antwortende.answerers_g_{B}', 0)} → {n(f'antwortende.answerers_g_{M}', 0)} "
        f"({n('antwortende.answerers_g_veraenderung_pct', 1, True)} %), auf Umgebungsfragen "
        f"{n(f'antwortende.answerers_u_{B}', 0)} → {n(f'antwortende.answerers_u_{M}', 0)} "
        f"({n('antwortende.answerers_u_veraenderung_pct', 1, True)} %) (T10).",
        "",
        "## TF3 Inhalte",
        "",
        f"- **Textlänge ohne Code (Median):** {n(f'{t1}.textlaenge_median.wert_{B}', 0)} → "
        f"{n(f'{t1}.textlaenge_median.wert_{M}', 0)} Zeichen "
        f"({n(f'{t1}.textlaenge_median.veraenderung_{M}_pct', 1, True)} %), "
        f"{pi(f'{t1}.textlaenge_median.ausserhalb_pi_{M}')} des Vorhersageintervalls; in beiden "
        f"Gruppen (G {n(f'tf3.textlaenge_g_{B}', 0)} → "
        f"{n(f'tf3.textlaenge_g_{M}', 0)}, U {n(f'tf3.textlaenge_u_{B}', 0)} → "
        f"{n(f'tf3.textlaenge_u_{M}', 0)}) (F17).",
        f"- **KI-Tags:** Anteil {p(f'{t1}.ki_tag.wert_{B}', 1)} → {p(f'{t1}.ki_tag.wert_{M}', 1)}"
        f" (2026: {p(f'{t1}.ki_tag.wert_2026', 1)}) (F18).",
        f"- **Themen:** nur {n('tf3.themen.bestaetigt', 0)} von {n('tf3.themen.anzahl', 0)} "
        "Themen von beiden Prüfmodellen bestätigt → nur als Hinweis. Größter Zuwachs "
        f"{get(k, 'tf3.themen.groesster_zuwachs.code')} "
        f"({n('tf3.themen.groesster_zuwachs.pp', 1, True)} Pp.), größter Rückgang "
        f"{get(k, 'tf3.themen.groesster_rueckgang.code')} "
        f"({n('tf3.themen.groesster_rueckgang.pp', 1, True)} Pp.), beide nicht bestätigt "
        "(F19, F20, T8).",
        "",
        "## Grenzen, die bei jeder Aussage mitgelten",
        "",
        "- Alle Einordnungen (Tags, Fragen, Themen) stammen von lokalen Sprachmodellen; keine "
        f"Person hat sie geprüft (D30). Die Kodiermodelle stimmten nur gering bis mäßig überein "
        f"(κ {fmt_num(min(kappas), 2)}–{fmt_num(max(kappas), 2)}); ein drittes Modell stützte "
        "den Konsens, geprüft nur an eindeutigen Fällen (T4). Die Testmengen der "
        "Klassifikatoren AP10 und D35 enthielten nur Fragen, bei denen beide Kodiermodelle "
        "einig waren; bei Grenzfällen weicht der Klassifikator häufiger ab "
        "(`docs/methode_tf2.md`)."
        + (
            " Die neue Messung (D39) wurde dagegen auf einer Zufallsprüfmenge mit Grenzfällen "
            "bewertet; ihre Referenz ist die Mehrheit dreier Sprachmodelle, geprüft durch ein "
            "viertes (D40). Alle Abweichungen sind Abweichungen vom Modellpanel, keine "
            "Fehlerquoten gegenüber Menschen."
            if "haupt" in k["tf2"]
            else ""
        ),
        "- Score, Schließung und `answer_count` sind heutige Werte; Antwortkennzahlen nutzen "
        "deshalb nur das 7-Tage-Fenster. 2025/2026 haben kleine Fallzahlen.",
        "- Ein Oktober je Jahr; keine Vergleichsplattform. Literaturabgleich in "
        "`results/checks.md`.",
        "",
    ]
    if "text_tags" in k.get("tf2", {}):
        tt = "tf2.text_tags"
        if "haupt" in k["tf2"]:  # seit D39 ersetzt die neue Messung die Runde aus D35
            role = "Gegenprobe; ersetzt durch die neue Messung (D39)"
        elif get(k, f"{tt}.hauptmessung"):
            role = "Hauptmessung für den Anteil Grundlagen/Umgebung (Kriterien aus D35 erfüllt)"
        else:
            role = "nur Gegenprobe (Kriterien aus D35 nicht erfüllt)"
        bullet = (
            f"- **Je Frage aus Text + Tags (D35):** Referenz aus Qwen/Phi-4 mit Tags (κ = "
            f"{n(f'{tt}.kappa_modelle', 2)}, Prüfmodell κ = {n(f'{tt}.pruefung_kappa', 2)}); "
            f"bester Klassifikator {NAMES_TT.get(get(k, f'{tt}.gewinner'), '?')} "
            f"({'Text + Tags' if get(k, f'{tt}.mit_tags') else 'nur Text'}) mit Macro-F1 "
            f"{n(f'{tt}.macro_f1', 2)} "
            f"[{n(f'{tt}.ci_low', 2)}; {n(f'{tt}.ci_high', 2)}], nur G/U "
            f"{n(f'{tt}.macro_f1_nur_gu', 2)} ({get(k, f'{tt}.n_s_test')} S-Testfragen). "
            f"Auf alle Fragen angewendet (D36, gezählt; ohne Korrektur, weil sie für D35 nicht "
            f"bestimmt ist): Anteil Umgebung {p(f'{tt}.anteil_u_{B}', 0)} ({B}) → "
            f"{p(f'{tt}.anteil_u_{M}', 0)} ({M}) (AP10 ebenfalls gezählt: "
            f"{p(f'tf2.text.anteil_u_{B}', 0)} → {p(f'tf2.text.anteil_u_{M}', 0)}); Grundlagen "
            f"{n(f'{tt}.veraenderung_g_{M}_pct_gezaehlt', 0, True)} %, Umgebung "
            f"{n(f'{tt}.veraenderung_u_{M}_pct_gezaehlt', 0, True)} % (Differenz "
            f"{n(f'{tt}.differenz_pp_{M}_gezaehlt', 1, True)} Pp.; Wiedergabe "
            f"{p(f'{tt}.wiedergabe_gleich', 1)}). Rolle: {role}; F24, T7b, T7c."
        )
        idx = next(i for i, x in enumerate(lines) if x.startswith("- **Ohne Tags"))
        lines.insert(idx + 1, bullet)
    return "\n".join(lines)


def main() -> None:
    k = collect()
    (R / "kennzahlen.json").write_text(json.dumps(k, indent=2, ensure_ascii=False) + "\n",
                                       encoding="utf-8")  # fmt: skip
    text = report(k)
    (R / "ergebnisse.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
