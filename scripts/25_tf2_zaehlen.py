"""AP22 und AP23: Zählen, korrigieren je Zeitraum, Zerlegung und Gegenproben (D39 Regel 9–10).

uv run python scripts/25_tf2_zaehlen.py zaehlen      # gezählt + PPI je Zeitraum, Forman, Trend
uv run python scripts/25_tf2_zaehlen.py gegenproben  # Kitagawa (Tags, Länge), unsicher, Score, KI
uv run python scripts/25_tf2_zaehlen.py bericht      # results/tf2_mixed/bericht.md

Eingaben: data/interim/tf2_mixed/alle/<jahr>.parquet (AP21), pruef_<gewinner>.parquet (AP20).
Ausgaben: data/processed/tf2_counts.csv (lange Form: year, population, label, metric, value),
data/processed/tf2_zerlegung.csv, data/processed/tf2_tags_top.csv,
results/tf2_mixed/{zaehlung.json, gegenproben.json, bericht.md}.
Kennzahlen D34: Fragen je Kategorie absolut, Anteil an allen Fragen, Veränderung in %,
Differenz U − G in Prozentpunkten. Keine Ursachenbehauptung (CLAUDE.md Regel 8).
"""

import json
import sys
from datetime import datetime

import numpy as np
import polars as pl

from sov import config
from sov.decompose import decompose_years, quantile_groups, tag_group_table
from sov.io import load_questions
from sov.its import fit_pretrend
from sov.quantify import diff_pp, forman_adjust, interval, pct_change, ppi_bootstrap

OUT = config.TF2_DIR
INTERIM = config.TF2_INTERIM
ALLE = INTERIM / "alle"
P = config.PROCESSED_DIR
CATS = list(config.QUESTION_CATEGORIES)
YEARS = list(range(config.TREND_START, config.YEARS[-1] + 1))
PAIRS = {"haupt": (config.BASE_YEAR, config.MAIN_POST_YEAR),
         "placebo": (config.PLACEBO_BASE_YEAR, config.PLACEBO_COMPARE_YEAR)}  # fmt: skip
SEED_BOOT = config.SEED + 22
G, U, S = (CATS.index(c) for c in ("G", "U", "S"))


def de(x: float, d: int = 1) -> str:
    return f"{x:.{d}f}".replace(".", ",")


def de_int(x: float) -> str:
    return f"{round(x):,}".replace(",", ".")


def pct(x: float, d: int = 1) -> str:
    return f"{100 * x:.{d}f} %".replace(".", ",")


def signed(x: float, d: int = 1) -> str:
    return ("+" if x > 0 else "") + de(x, d)


def period_index(y: int) -> int:
    for i, (a, b) in enumerate(config.TF2_PERIODS):
        if a <= y <= b:
            return i
    raise ValueError(y)


def winner() -> str:
    return json.loads((OUT / "auswahl.json").read_text(encoding="utf-8"))["gewinner"]


def load_all() -> pl.DataFrame:
    return pl.concat([pl.read_parquet(ALLE / f"{y}.parquet") for y in YEARS])


def holdout() -> pl.DataFrame:
    """Prüffragen mit Panel-Mehrheit und Vorhersage des gewählten Endmodells (AP20)."""
    return pl.read_parquet(INTERIM / f"pruef_{winner()}.parquet").select("year", "label", "pred")


# ----------------------------------------------------------------------------- zaehlen
def counted_matrix(d: pl.DataFrame) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """-> (gezählte Anzahlen Jahre × Kategorien, Fragen je Jahr, gezählte Anteile)."""
    g = d.group_by("year", "label").len()
    n = np.zeros((len(YEARS), len(CATS)))
    for y, lab, k in g.rows():
        n[YEARS.index(y), CATS.index(lab)] = k
    tot = n.sum(axis=1)
    return n, tot, n / tot[:, None]


def _pair_stats(shares: np.ndarray, tot: np.ndarray, a: int, b: int) -> dict:
    """Kennzahlen D34 für ein Jahrespaar aus Anteilen (Jahre × Kategorien) oder Ziehungen."""
    ia, ib = YEARS.index(a), YEARS.index(b)
    n = shares * tot[:, None] if shares.ndim == 2 else shares * tot[None, :, None]
    na, nb = n[..., ia, :], n[..., ib, :]
    return {
        "veraenderung_g_pct": pct_change(na[..., G], nb[..., G]),
        "veraenderung_u_pct": pct_change(na[..., U], nb[..., U]),
        "veraenderung_s_pct": pct_change(na[..., S], nb[..., S]),
        "differenz_pp": diff_pp(na[..., G], nb[..., G], na[..., U], nb[..., U]),
        "anteil_u_gu_von": na[..., U] / (na[..., U] + na[..., G]),
        "anteil_u_gu_bis": nb[..., U] / (nb[..., U] + nb[..., G]),
    }


def zaehlen() -> None:
    d = load_all()
    n_cnt, tot, counted = counted_matrix(d)
    h = holdout()
    per = [period_index(y) for y in YEARS]
    hold = []
    for i in range(len(config.TF2_PERIODS)):
        sub = h.filter(pl.col("year").map_elements(period_index, return_dtype=pl.Int64) == i)
        hold.append((sub["pred"].to_list(), sub["label"].to_list()))
    point, boots = ppi_bootstrap(counted, per, hold, CATS, config.TF2_BOOTSTRAP, SEED_BOOT)
    # Forman (2008) je Zeitraum als Gegenprobe
    forman = np.full_like(counted, np.nan)
    conf_p = []
    for i, (pred, true) in enumerate(hold):
        conf = [[sum(1 for p, t in zip(pred, true, strict=True) if t == a and p == b)
                 for b in CATS] for a in CATS]  # fmt: skip
        conf_p.append(conf)
        for j in range(len(YEARS)):
            if per[j] == i:
                adj = forman_adjust(counted[j], conf)
                if adj is not None:
                    forman[j] = adj
    # lange Tabelle
    rows = []
    for j, y in enumerate(YEARS):
        for k, lab in enumerate(CATS):
            lo, hi = interval(boots[:, j, k])
            vals = {"n_gezaehlt": n_cnt[j, k], "anteil_gezaehlt": counted[j, k],
                    "anteil_korrigiert": point[j, k], "anteil_ci_low": lo, "anteil_ci_high": hi,
                    "n_korrigiert": point[j, k] * tot[j], "n_ci_low": lo * tot[j],
                    "n_ci_high": hi * tot[j], "anteil_forman": forman[j, k],
                    "n_jahr": tot[j]}  # fmt: skip
            rows += [{"year": y, "population": "klassisch", "label": lab, "metric": m,
                      "value": float(v)} for m, v in vals.items()]  # fmt: skip
        gu = boots[:, j, U] / (boots[:, j, U] + boots[:, j, G])
        lo, hi = interval(gu)
        for m, v in {"anteil_u_gu_gezaehlt": counted[j, U] / (counted[j, U] + counted[j, G]),
                     "anteil_u_gu_korrigiert": point[j, U] / (point[j, U] + point[j, G]),
                     "anteil_u_gu_ci_low": lo, "anteil_u_gu_ci_high": hi}.items():  # fmt: skip
            rows.append({"year": y, "population": "klassisch", "label": "U/(G+U)", "metric": m,
                         "value": float(v)})  # fmt: skip
    pl.DataFrame(rows).write_csv(P / "tf2_counts.csv")
    # Kennzahlen je Jahrespaar
    res = {"datum": datetime.now().isoformat(timespec="seconds"), "verfahren": winner(),
           "fragen_gesamt": int(tot.sum()), "bootstrap": config.TF2_BOOTSTRAP,
           "seed": SEED_BOOT, "pruef_je_zeitraum": {f"{a}–{b}": len(hold[i][0]) for i, (a, b)
                                                     in enumerate(config.TF2_PERIODS)},
           "korrektur_je_zeitraum": {f"{a}–{b}": dict(zip(CATS, (point - counted)[
               per.index(i)].tolist(), strict=True)) for i, (a, b)
               in enumerate(config.TF2_PERIODS)},
           "konfusion_je_zeitraum": conf_p}  # fmt: skip
    for key, (a, b) in PAIRS.items():
        st_c = _pair_stats(counted, tot, a, b)
        st_p = _pair_stats(point, tot, a, b)
        st_b = _pair_stats(boots, tot, a, b)
        st_f = _pair_stats(forman, tot, a, b)
        res[key] = {"von": a, "bis": b}
        for m in st_p:
            lo, hi = interval(st_b[m])
            res[key][m] = {"gezaehlt": float(st_c[m]), "korrigiert": float(st_p[m]),
                           "ci_low": lo, "ci_high": hi, "forman": float(st_f[m])}  # fmt: skip
    # Fortschreibung 2015–2022 (korrigierte Werte; Intervall ohne Unsicherheit der Korrektur)
    trend = {}
    for name, vals, scale in (
        ("fragen_g", point[:, G] * tot, "log"),
        ("fragen_u", point[:, U] * tot, "log"),
        ("anteil_u_gu", point[:, U] / (point[:, U] + point[:, G]), "logit"),
    ):
        fit = {r["year"]: r for r in fit_pretrend(YEARS, vals.tolist(), scale)}
        trend[name] = {str(y): {k: fit[y][k] for k in ("observed", "expected", "pi_low",
                                                       "pi_high", "deviation_pct",
                                                       "outside_pi")}
                       for y in YEARS if y > config.BASE_YEAR}  # fmt: skip
    res["fortschreibung"] = trend
    res["je_jahr"] = {str(y): {"n_jahr": int(tot[j]),
                               **{f"anteil_{c.lower()}": float(point[j, k])
                                  for k, c in enumerate(CATS)},
                               **{f"anteil_{c.lower()}_gezaehlt": float(counted[j, k])
                                  for k, c in enumerate(CATS)},
                               **{f"fragen_{c.lower()}": float(point[j, k] * tot[j])
                                  for k, c in enumerate(CATS)}}
                      for j, y in enumerate(YEARS)}  # fmt: skip
    (OUT / "zaehlung.json").write_text(json.dumps(res, indent=2, ensure_ascii=False) + "\n",
                                       encoding="utf-8")  # fmt: skip
    h_ = res["haupt"]
    print(f"2022 → 2024: G {de(h_['veraenderung_g_pct']['korrigiert'])} %, U "
          f"{de(h_['veraenderung_u_pct']['korrigiert'])} %, Differenz "
          f"{signed(h_['differenz_pp']['korrigiert'])} Pp. [{de(h_['differenz_pp']['ci_low'])}; "
          f"{de(h_['differenz_pp']['ci_high'])}]")  # fmt: skip


# ----------------------------------------------------------------------------- gegenproben
def _counted_pair(d: pl.DataFrame, a: int, b: int) -> dict:
    """Gezählte Kennzahlen D34 auf einer Teilmenge (ohne Korrektur)."""
    g = dict(((y, lab), k) for y, lab, k in d.group_by("year", "label").len().rows())
    return {
        "veraenderung_g_pct": pct_change(g.get((a, "G"), 0), g.get((b, "G"), 0)),
        "veraenderung_u_pct": pct_change(g.get((a, "U"), 0), g.get((b, "U"), 0)),
        "differenz_pp": diff_pp(g.get((a, "G"), 0), g.get((b, "G"), 0), g.get((a, "U"), 0),
                                g.get((b, "U"), 0)),
        "fragen": {str(a): sum(v for (y, _), v in g.items() if y == a),
                   str(b): sum(v for (y, _), v in g.items() if y == b)},
    }  # fmt: skip


def gegenproben() -> None:
    d = load_all()
    q = load_questions(["question_id", "tags", "score", "n_ai_tags", "body_len_nocode"])
    d = d.join(q, on="question_id", how="left")
    years = sorted({y for p in PAIRS.values() for y in p})
    dd = d.filter(pl.col("year").is_in(years)).with_columns(is_u=pl.col("label") == "U")
    cand = pl.read_csv(P / "tags_candidates.csv")["tag"].to_list()
    res = {"datum": datetime.now().isoformat(timespec="seconds"), "verfahren": winner()}
    rows = []
    # 1. Zerlegung zwischen/innerhalb der Tags (Kitagawa 1955), gezählte Labels
    tab = tag_group_table(dd.select("year", "tags", "is_u"), cand)
    res["zerlegung_tags"] = {}
    for key, (a, b) in PAIRS.items():
        r = {k: v * 100 for k, v in decompose_years(tab, a, b).items()}  # Prozentpunkte
        res["zerlegung_tags"][key] = r
        rows += [{"art": "tags", "vergleich": key, "teil": k, "pp": v} for k, v in r.items()]
    # 2. dieselbe Rechnung nach Länge (Fünftel des Basisjahres, Textlänge ohne Code)
    base = dd.filter(pl.col("year") == config.BASE_YEAR)["body_len_nocode"].to_numpy()
    cuts = np.quantile(base, [0.2, 0.4, 0.6, 0.8]).tolist()
    dl = dd.with_columns(gruppe=pl.Series(quantile_groups(dd["body_len_nocode"].to_numpy(), cuts)))
    ltab = (dl.group_by("year", "gruppe").agg(n=pl.len(), u=pl.col("is_u").sum())
            .with_columns(gewicht=pl.col("n") / pl.col("n").sum().over("year"),
                          anteil=pl.col("u") / pl.col("n"))
            .select("year", "gruppe", "gewicht", "anteil"))  # fmt: skip
    res["zerlegung_laenge"] = {"grenzen_zeichen": cuts}
    for key, (a, b) in PAIRS.items():
        r = {k: v * 100 for k, v in decompose_years(ltab, a, b).items()}
        res["zerlegung_laenge"][key] = r
        rows += [{"art": "laenge", "vergleich": key, "teil": k, "pp": v} for k, v in r.items()]
    pl.DataFrame(rows).write_csv(P / "tf2_zerlegung.csv")
    # U-Anteil der 20 häufigsten Kandidaten-Tags 2022 und 2024 (F30 rechts)
    a, b = PAIRS["haupt"]
    top = (pl.read_csv(P / "tags_candidates.csv").sort("n_2022", descending=True).head(20)
           ["tag"].to_list())  # fmt: skip
    t2 = (dd.filter(pl.col("year").is_in([a, b])).explode("tags")
          .filter(pl.col("tags").is_in(top))
          .group_by("tags", "year").agg(n=pl.len(), anteil_u=pl.col("is_u").mean())
          .sort("tags", "year"))  # fmt: skip
    t2.rename({"tags": "tag"}).write_csv(P / "tf2_tags_top.csv")
    # 3. unsichere 10 % weglassen, mit Grenzen (nur gültig, wenn „unsicher“ öfter abweicht)
    fehler = json.loads((OUT / "fehler.json").read_text(encoding="utf-8"))
    sure = d.filter(~pl.col("unsicher"))
    res["ohne_unsicher"] = {"gueltig": bool(fehler["unsicher_mehr_abweichungen"]),
                            **_counted_pair(sure, a, b)}  # fmt: skip
    bounds = {}
    for y in (a, b):
        dy = d.filter(pl.col("year") == y)
        n, u_s = dy.height, int(((dy["label"] == "U") & ~dy["unsicher"]).sum())
        n_uns = int(dy["unsicher"].sum())
        bounds[str(y)] = {"anteil_u_unten": u_s / n, "anteil_u_oben": (u_s + n_uns) / n,
                          "anteil_unsicher": n_uns / n}  # fmt: skip
    res["ohne_unsicher"]["grenzen"] = bounds
    # 4. Score ≥ 1 und 5. ohne KI-Fragen (KI-Tag oder Treffer der D37-Wortliste)
    res["score_ge_1"] = _counted_pair(d.filter(pl.col("score") >= 1), a, b)
    ki = set(pl.read_parquet(P / "topics_all" / "ki_treffer.parquet")["question_id"].to_list())
    no_ai = d.filter((pl.col("n_ai_tags") == 0) & ~pl.col("question_id").is_in(list(ki)))
    res["ohne_ki"] = {**_counted_pair(no_ai, a, b),
                      "ausgeschlossen": d.height - no_ai.height}  # fmt: skip
    res["alle_gezaehlt"] = _counted_pair(d, a, b)
    res["placebo_gezaehlt"] = _counted_pair(d, *PAIRS["placebo"])
    # 6. die bisherigen Wege unverändert daneben (aus kennzahlen.json)
    k = json.loads((config.RESULTS_DIR / "kennzahlen.json").read_text(encoding="utf-8"))["tf2"]
    res["andere_wege"] = {
        "tags": {"differenz_pp": k["differenz_pp_2024"], "placebo_pp": k["placebo_pp"]},
        "text_ap10": {"differenz_pp_gezaehlt": k["text"]["differenz_pp_2024_gezaehlt"],
                      "differenz_pp_korrigiert": k["text"]["differenz_pp_2024_korrigiert"]},
        "text_tags_d35": {"differenz_pp_gezaehlt": k["text_tags"]["differenz_pp_2024_gezaehlt"]},
    }  # fmt: skip
    (OUT / "gegenproben.json").write_text(json.dumps(res, indent=2, ensure_ascii=False) + "\n",
                                          encoding="utf-8")  # fmt: skip
    print(json.dumps({kk: res[kk] for kk in ("zerlegung_tags", "zerlegung_laenge")}, indent=1))


# ----------------------------------------------------------------------------- bericht
def bericht() -> None:
    z = json.loads((OUT / "zaehlung.json").read_text(encoding="utf-8"))
    gp = json.loads((OUT / "gegenproben.json").read_text(encoding="utf-8"))
    fe = json.loads((OUT / "fehler.json").read_text(encoding="utf-8"))
    pa = json.loads((OUT / "panel.json").read_text(encoding="utf-8"))
    c = pl.read_csv(P / "tf2_counts.csv")

    def v(y: int, lab: str, m: str) -> float:
        return c.filter((pl.col("year") == y) & (pl.col("label") == lab)
                        & (pl.col("metric") == m))["value"].item()  # fmt: skip

    h, pb = z["haupt"], z["placebo"]

    def ci(x: dict, d: int = 1) -> str:
        return f"{signed(x['korrigiert'], d)} [{de(x['ci_low'], d)}; {de(x['ci_high'], d)}]"

    rolle = fe["rolle"]
    lines = [
        "# TF2 neu: Grundlagen und Umgebung aus Text + Tags (AP22, AP23, D39)", "",
        f"Erzeugt: {datetime.now():%d.%m.%Y %H:%M}. Verfahren: **{z['verfahren']}**, angewendet "
        f"auf alle {de_int(z['fragen_gesamt'])} klassischen Fragen 2015–2026. **Rolle:** {rolle}. "
        f"Referenz = Mehrheit dreier Sprachmodelle; geprüft durch ein viertes Modell "
        f"(κ = {de(pa['kriterium_a']['kappa'], 2)}), nicht durch Menschen (D40). Beschreibend: "
        "Veränderungen werden beschrieben, nicht auf Ursachen zurückgeführt.", "",
        "## Fragen je Kategorie und Jahr", "",
        "Korrigiert = Prediction-Powered Inference je Zeitraum (gezählter Anteil + Anteil laut "
        "Panel − Anteil laut Klassifikator in den Prüffragen desselben Zeitraums; 95-%-Intervall "
        f"aus {z['bootstrap']} Bootstrap-Ziehungen der Prüffragen). Prüffragen je Zeitraum: "
        + ", ".join(f"{k} {n}" for k, n in z["pruef_je_zeitraum"].items()) + ".", "",
        "| Jahr | Fragen | G gezählt | G korrigiert [95-%-KI] | U gezählt | U korrigiert [95-%-KI] "
        "| S korrigiert | U an G+U korrigiert |", "|---|---|---|---|---|---|---|---|",
    ]  # fmt: skip
    for y in YEARS:
        lines.append(
            f"| {y} | {de_int(v(y, 'G', 'n_jahr'))} | {pct(v(y, 'G', 'anteil_gezaehlt'))} | "
            f"{pct(v(y, 'G', 'anteil_korrigiert'))} [{pct(v(y, 'G', 'anteil_ci_low'))}; "
            f"{pct(v(y, 'G', 'anteil_ci_high'))}] | {pct(v(y, 'U', 'anteil_gezaehlt'))} | "
            f"{pct(v(y, 'U', 'anteil_korrigiert'))} [{pct(v(y, 'U', 'anteil_ci_low'))}; "
            f"{pct(v(y, 'U', 'anteil_ci_high'))}] | {pct(v(y, 'S', 'anteil_korrigiert'))} | "
            f"{pct(v(y, 'U/(G+U)', 'anteil_u_gu_korrigiert'))} |")  # fmt: skip
    a, b = h["von"], h["bis"]
    lines += [
        "", f"## Vorher/nachher {a} → {b} (Kennzahlen D34)", "",
        "| Kennzahl | gezählt | korrigiert [95-%-KI] | Forman (Gegenprobe) | Placebo "
        f"{pb['von']} → {pb['bis']} korrigiert [95-%-KI] |", "|---|---|---|---|---|",
    ]  # fmt: skip
    for m, name in (("veraenderung_g_pct", "Veränderung G in %"),
                    ("veraenderung_u_pct", "Veränderung U in %"),
                    ("differenz_pp", "Differenz U − G in Pp.")):  # fmt: skip
        lines.append(f"| {name} | {signed(h[m]['gezaehlt'])} | {ci(h[m])} | "
                     f"{signed(h[m]['forman'])} | {ci(pb[m])} |")  # fmt: skip
    for m, name in (("anteil_u_gu_von", f"U an G+U {a}"), ("anteil_u_gu_bis", f"U an G+U {b}")):
        lines.append(f"| {name} | {pct(h[m]['gezaehlt'])} | {pct(h[m]['korrigiert'])} "
                     f"[{pct(h[m]['ci_low'])}; {pct(h[m]['ci_high'])}] | {pct(h[m]['forman'])} | "
                     f"{pct(pb[m]['korrigiert'])} |")  # fmt: skip
    ft = z["fortschreibung"]
    lines += [
        "", "## Fortschreibung des Trends 2015–2022 (korrigierte Werte)", "",
        "| Größe | Jahr | beobachtet | erwartet | 95-%-Vorhersageintervall | Abweichung |",
        "|---|---|---|---|---|---|",
    ]  # fmt: skip
    for name, lab, f in (("fragen_g", "Fragen G", de_int), ("fragen_u", "Fragen U", de_int),
                         ("anteil_u_gu", "U an G+U", pct)):  # fmt: skip
        for y in (2023, 2024):
            r = ft[name][str(y)]
            out = {"darunter": " (unter dem Intervall)", "darüber": " (über dem Intervall)"}.get(
                r["outside_pi"], ""
            )
            lines.append(f"| {lab} | {y} | {f(r['observed'])} | {f(r['expected'])} | "
                         f"{f(r['pi_low'])} – {f(r['pi_high'])} | "
                         f"{signed(r['deviation_pct'])} %{out} |")  # fmt: skip
    lines += ["", "Das Vorhersageintervall berücksichtigt nur die Streuung um den Trend, nicht "
              "die Unsicherheit der Korrektur.", ""]  # fmt: skip
    zt, zl = gp["zerlegung_tags"], gp["zerlegung_laenge"]
    oa = gp["andere_wege"]
    lines += [
        "## Gegenproben (D39 Regel 10, nur berichtet)", "",
        "**Zerlegung der Veränderung des U-Anteils an allen Fragen** (gezählt, in Pp.; Kitagawa "
        "1955; jede Frage zu gleichen Teilen auf ihre Kandidaten-Tags, Fragen ohne Kandidaten-Tag "
        "als eigene Gruppe):", "",
        "| Vergleich | gesamt | zwischen den Tags | innerhalb der Tags | zwischen den Längen | "
        "innerhalb der Längen |", "|---|---|---|---|---|---|",
        *[f"| {PAIRS[k][0]} → {PAIRS[k][1]} | {signed(zt[k]['gesamt'], 2)} | "
          f"{signed(zt[k]['zwischen'], 2)} | {signed(zt[k]['innerhalb'], 2)} | "
          f"{signed(zl[k]['zwischen'], 2)} | {signed(zl[k]['innerhalb'], 2)} |" for k in PAIRS],
        "", "Längen = Fünftel der Textlänge ohne Code, Grenzen aus "
        f"{config.BASE_YEAR}: " + ", ".join(de(x, 0) for x in zl["grenzen_zeichen"]) + " Zeichen.",
        "", "**Weitere Gegenproben, Differenz U − G 2022 → 2024 in Pp. (gezählt):**", "",
        "| Variante | Fragen 2022 | Fragen 2024 | Veränderung G | Veränderung U | Differenz |",
        "|---|---|---|---|---|---|",
    ]  # fmt: skip
    for key, name in (("alle_gezaehlt", "alle Fragen (Hauptmessung, gezählt)"),
                      ("ohne_unsicher", "ohne die unsicheren 10 %"),
                      ("score_ge_1", "nur Score ≥ 1"),
                      ("ohne_ki", "ohne KI-Tag und ohne KI-Erwähnung")):  # fmt: skip
        r = gp[key]
        lines.append(f"| {name} | {de_int(r['fragen'][str(a)])} | {de_int(r['fragen'][str(b)])} "
                     f"| {signed(r['veraenderung_g_pct'])} % | {signed(r['veraenderung_u_pct'])} % "
                     f"| {signed(r['differenz_pp'])} |")  # fmt: skip
    gr = gp["ohne_unsicher"]["grenzen"]
    lines += [
        "", f"„Ohne die unsicheren 10 %“ ist "
        f"{'gültig' if gp['ohne_unsicher']['gueltig'] else 'nur berichtet, nicht gültig'} "
        "(D39 Regel 10: nur gültig, wenn „unsicher“ in der Prüfmenge nachweislich häufiger "
        "abweicht). Grenzen für den U-Anteil, wenn alle unsicheren Fragen U bzw. keine U wären: "
        + "; ".join(f"{y}: {pct(x['anteil_u_unten'])} – {pct(x['anteil_u_oben'])}"
                    for y, x in gr.items()) + ".",
        "", "**Die bisherigen Wege, unverändert:** Tag-Gruppen (AP07) Differenz "
        f"{signed(oa['tags']['differenz_pp'])} Pp. (Placebo {signed(oa['tags']['placebo_pp'])}); "
        f"nur Text (AP10) gezählt {signed(oa['text_ap10']['differenz_pp_gezaehlt'])}, korrigiert "
        f"{signed(oa['text_ap10']['differenz_pp_korrigiert'])}; Text + Tags (D35) gezählt "
        f"{signed(oa['text_tags_d35']['differenz_pp_gezaehlt'])}.",
    ]  # fmt: skip
    (OUT / "bericht.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    step = sys.argv[1] if len(sys.argv) > 1 else "zaehlen"
    {"zaehlen": zaehlen, "gegenproben": gegenproben, "bericht": bericht}[step]()
