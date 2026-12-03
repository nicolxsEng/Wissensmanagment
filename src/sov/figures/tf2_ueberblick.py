"""F25–F27: Abbildungen, die TF2 direkt beantworten (Anteile Grundlagen/Umgebung im Verlauf).

F25 Zusammensetzung aller Fragen 2015–2026 nach der neuen Messung aus Text + Tags (D39, AP22):
    oben Anzahl je Kategorie (gezählt; Balkenhöhe = alle klassischen Fragen), unten Anteil in %,
    Strich mit 95-%-Intervall = Grenze G/U nach Korrektur (PPI je Zeitraum, D39 Regel 9).
    Vor AP22 (ohne `tf2_counts.csv`): Text-Weg AP10 mit Forman-Korrektur wie bisher.
F26 Vorher/nachher: Veränderung der Fragen je Gruppe in %, 2019 → 2021 (Placebo, vor ChatGPT)
    gegen 2022 → 2024, für alle Messwege; die neue Messung zuerst (korrigiert, mit Intervall)
F27 Anteil Umgebung an Grundlagen + Umgebung je Messweg (Small Multiples, gleiche Achse),
    graues Band = Spannweite 2015–2022; neue Messung zuerst, mit 95-%-Intervall

„Hauptmessung“ steht nur an der neuen Messung und nur, wenn Kriterium (a) und (b) erfüllt sind
(`results/tf2_mixed/fehler.json`, D39 Regel 8); sonst trägt kein Weg diesen Namen.
"""

import json

import matplotlib.pyplot as plt
import numpy as np
import polars as pl
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

from sov import config
from sov.groups import share_within_pair
from sov.plotting.style import (
    CM,
    COLORS,
    _de_number,
    add_chatgpt_marker,
    apply_style,
    de_formatter,
    save_fig,
)
from sov.report import pct_change

P = config.PROCESSED_DIR
YEARS = list(range(config.TREND_START, config.YEARS[-1] + 1))
KAT = {"G": "grundlagen", "U": "umgebung", "S": "sonstige"}
NAME = {"G": "Grundlagen", "U": "Umgebung", "S": "Sonstige"}


# ----------------------------------------------------------------------------- Daten
def _text_counts(messung: str, col: str = "n") -> dict[str, dict[int, float]]:
    d = pl.read_csv(P / "text_counts_all.csv").filter(pl.col("messung") == messung)
    return {
        lab: dict(zip(*d.filter(pl.col("label") == lab).select("year", col), strict=True))
        for lab in ("G", "U", "S")
    }


def _tag_counts() -> dict[str, dict[int, float]]:
    gi = pl.read_csv(P / "group_index.csv").filter(
        (pl.col("variante") == "runde2")
        & (pl.col("population") == "klassisch")
        & (pl.col("zaehlung") == "beide")
    )
    out = {
        g: dict(zip(*gi.filter(pl.col("gruppe") == g).select("year", "n_group"), strict=True))
        for g in ("G", "U")
    }
    g = gi.filter(pl.col("gruppe") == "G")
    out["alle"] = dict(zip(*g.select("year", "n_total"), strict=True))
    return out


def _mixed() -> dict | None:
    """Neue Messung (D39, AP22): Anzahlen korrigiert und gezählt, Intervalle, Rolle.

    None, solange `tf2_counts.csv` fehlt (vor AP22).
    """
    f = P / "tf2_counts.csv"
    if not f.exists():
        return None
    d = pl.read_csv(f)

    def get(lab: str, m: str) -> dict[int, float]:
        s = d.filter((pl.col("label") == lab) & (pl.col("metric") == m))
        return dict(zip(*s.select("year", "value"), strict=True))

    out: dict = {lab: get(lab, "n_korrigiert") for lab in ("G", "U", "S")}
    out["gezaehlt"] = {lab: get(lab, "n_gezaehlt") for lab in ("G", "U", "S")}
    out["anteil"] = {lab: get(lab, "anteil_gezaehlt") for lab in ("G", "U", "S")}
    out["anteil_korr"] = {lab: get(lab, "anteil_korrigiert") for lab in ("G", "U", "S")}
    out["anteil_ci"] = {lab: (get(lab, "anteil_ci_low"), get(lab, "anteil_ci_high"))
                        for lab in ("G", "U", "S")}  # fmt: skip
    out["gu"] = tuple(get("U/(G+U)", f"anteil_u_gu_{m}")
                      for m in ("korrigiert", "ci_low", "ci_high"))  # fmt: skip
    fe = config.TF2_DIR / "fehler.json"
    out["haupt"] = bool(json.loads(fe.read_text(encoding="utf-8"))["hauptmessung"])
    out["paare"] = json.loads((config.TF2_DIR / "zaehlung.json").read_text(encoding="utf-8"))
    return out


def _mixed_name(m: dict, sep: str = "\n") -> str:
    return f"Text + Tags{sep}({'Hauptmessung, ' if m['haupt'] else ''}D39, korrigiert)"


def _messwege() -> list[tuple[str, dict]]:
    out = []
    m = _mixed()
    if m is not None:
        out.append((_mixed_name(m), m))
    return out + [
        ("Tags\n(Gruppen, AP07)", _tag_counts()),
        ("Fragetext\n(SetFit, AP10)", _text_counts("ap10")),
        ("Fragetext, Referenz mit Tags\n(SetFit, D35)", _text_counts("d35")),
    ]


def _de(x: float, d: int = 0, sign: bool = False) -> str:
    s = _de_number(x, d)
    return ("+" + s) if sign and x > 0 else s


# ----------------------------------------------------------------------------- F25
def make_f25() -> list[str]:
    apply_style()
    m = _mixed()
    if m is None:  # vor AP22: Text-Weg AP10 wie bisher
        raw, adj = _text_counts("ap10"), _text_counts("ap10", "n_adjusted")
    else:
        raw = m["gezaehlt"]
    x = np.array(YEARS)
    G, U, S = (np.array([raw[k][y] for y in YEARS], dtype=float) for k in ("G", "U", "S"))
    N = G + U + S
    if m is None:
        g_adj = np.array([adj["G"][y] for y in YEARS]) / N * 100
        g_lo = g_hi = None
    else:
        g_adj = np.array([m["anteil_korr"]["G"][y] for y in YEARS]) * 100
        g_lo = np.array([m["anteil_ci"]["G"][0][y] for y in YEARS]) * 100
        g_hi = np.array([m["anteil_ci"]["G"][1][y] for y in YEARS]) * 100
        h = m["paare"]["haupt"]
        note = tuple(
            f"{NAME[k]} {_de(h[key]['korrigiert'])} % "
            f"[{_de(h[key]['ci_low'])}; {_de(h[key]['ci_high'])}]"
            for k, key in (("G", "veraenderung_g_pct"), ("U", "veraenderung_u_pct"))
        )
        dp = h["differenz_pp"]
        sg = {k: ("+" if dp[k] > 0 else "") + _de(dp[k])
              for k in ("korrigiert", "ci_low", "ci_high")}  # fmt: skip
        note += (f"Differenz U − G {sg['korrigiert']} Pp. [{sg['ci_low']}; {sg['ci_high']}]",)
    conf = np.isin(x, config.CONFIRM_YEARS)

    fig, (a1, a2) = plt.subplots(
        2, 1, figsize=(16 * CM, 12 * CM), sharex=True, gridspec_kw={"hspace": 0.18}
    )

    def stack(ax, parts):
        bottom = np.zeros(len(x))
        for k, v in zip(("G", "U", "S"), parts, strict=True):
            for xi, b, vi, c in zip(x, bottom, v, conf, strict=True):
                ax.bar(xi, vi, bottom=b, width=0.72, color=COLORS[KAT[k]], alpha=0.45 if c else 1,
                       edgecolor="white", linewidth=0.8)  # fmt: skip
            bottom = bottom + v

    # oben: Anzahl
    stack(a1, (G, U, S))
    a1.set_ylabel("Fragen im Oktober")
    a1.yaxis.set_major_formatter(de_formatter())
    a1.set_ylim(0, N.max() * 1.1)
    for xi, ni in zip(x, N, strict=True):
        txt = _de(ni / 1000, 0 if ni >= 10_000 else 1) + " Tsd."
        a1.text(xi, ni + N.max() * 0.012, txt, ha="center", va="bottom", fontsize=6.5,
                color=COLORS["ink2"])  # fmt: skip
    add_chatgpt_marker(a1)
    b, p = YEARS.index(config.BASE_YEAR), YEARS.index(config.MAIN_POST_YEAR)
    if m is None:
        note = (f"Grundlagen {_de(pct_change(G[p], G[b]))} %",
                f"Umgebung {_de(pct_change(U[p], U[b]))} %")  # fmt: skip
        head = f"{config.BASE_YEAR} bis {config.MAIN_POST_YEAR}:"
    else:
        head = f"{config.BASE_YEAR} bis {config.MAIN_POST_YEAR}, korrigiert\n(95-%-Intervall):"
    a1.text(config.BASE_YEAR + 0.9, N.max() * 0.78, "\n".join((head, *note)), fontsize=7.5,
            color=COLORS["ink2"], va="center",
            bbox={"fc": "white", "ec": "none", "pad": 1.5})  # fmt: skip

    # unten: Anteil
    stack(a2, (G / N * 100, U / N * 100, S / N * 100))
    a2.hlines(g_adj, x - 0.36, x + 0.36, color=COLORS["gesamt"], lw=1.4, zorder=4)
    if g_lo is not None:
        a2.vlines(x, g_lo, g_hi, color=COLORS["gesamt"], lw=0.9, zorder=4)
    for xi, gi, ui in zip(x, G / N * 100, U / N * 100, strict=True):
        a2.text(xi, gi + ui / 2, _de(ui), ha="center", va="center", fontsize=7, color="white",
                fontweight="bold")  # fmt: skip
        a2.text(xi, gi / 2, _de(gi), ha="center", va="center", fontsize=7, color="white")
    a2.set_ylabel("Anteil an allen Fragen")
    a2.yaxis.set_major_formatter(de_formatter(0, " %"))
    a2.set_ylim(0, 100)
    a2.grid(False)
    add_chatgpt_marker(a2, label=False)
    a2.set_xticks(YEARS)
    a2.set_xlim(YEARS[0] - 0.5, YEARS[-1] + 0.5)

    handles = [Patch(color=COLORS[KAT[k]]) for k in ("G", "U", "S")]
    handles.append(Line2D([], [], color=COLORS["gesamt"], lw=1.4))
    grenze = "Grenze G/U korrigiert" + ("" if m is None else " (95-%-Intervall)")
    fig.legend(handles, [NAME[k] for k in ("G", "U", "S")] + [grenze],
               ncol=4, loc="lower center", bbox_to_anchor=(0.5, 0.9))  # fmt: skip
    return save_fig(fig, "F25_zusammensetzung")


# ----------------------------------------------------------------------------- F26
def make_f26() -> list[str]:
    apply_style()
    mess = _messwege()
    alle = _tag_counts()["alle"]
    periods = [
        (config.PLACEBO_BASE_YEAR, config.PLACEBO_COMPARE_YEAR, "vor ChatGPT", "placebo"),
        (config.BASE_YEAR, config.MAIN_POST_YEAR, "nach ChatGPT", "haupt"),
    ]
    fig, axes = plt.subplots(
        1, 2, figsize=(16 * CM, (2.2 + 1.75 * len(mess)) * CM), sharey=True,
        gridspec_kw={"wspace": 0.08},
    )  # fmt: skip
    yb = np.arange(len(mess))[::-1].astype(float)
    h = 0.34
    bb = dict(boxstyle="square,pad=0.1", fc="white", ec="none")
    for ax, (a, b, label, key) in zip(axes, periods, strict=True):
        for yi, (_, d) in zip(yb, mess, strict=True):
            g, u = pct_change(d["G"][b], d["G"][a]), pct_change(d["U"][b], d["U"][a])
            ci = d["paare"][key] if "paare" in d else None
            for v, off, k in ((g, h / 2, "G"), (u, -h / 2, "U")):
                ax.barh(yi + off, v, height=h, color=COLORS[KAT[k]])
                left = v
                if ci is not None:  # Intervall der neuen Messung (PPI, D39 Regel 9)
                    r = ci[f"veraenderung_{k.lower()}_pct"]
                    ax.plot([r["ci_low"], r["ci_high"]], [yi + off] * 2, color=COLORS["gesamt"],
                            lw=1.0, solid_capstyle="butt", zorder=4)  # fmt: skip
                    left = min(v, r["ci_low"])
                ax.text(left - 1.5, yi + off, _de(v) + " %", va="center", ha="right", fontsize=7,
                        color=COLORS["ink2"], bbox=bb)  # fmt: skip
            ax.text(3, yi, _de(u - g, 1, sign=True) + " Pp.", va="center", ha="left",
                    fontsize=7.5, color=COLORS["gesamt"], fontweight="bold")  # fmt: skip
        tot = pct_change(alle[b], alle[a])
        ax.axvline(tot, color=COLORS["sonstige"], lw=0.9, ls=(0, (2, 2)), zorder=0)
        ax.text(tot, yb[0] + 0.62, "alle Fragen " + _de(tot) + " %", ha="center", va="bottom",
                fontsize=7, color=COLORS["ink2"], bbox=bb)  # fmt: skip
        ax.axvline(0, color=COLORS["axis"], lw=0.8)
        ax.set_xlim(-112, 24)
        ax.set_xticks([-100, -75, -50, -25, 0])
        ax.xaxis.set_major_formatter(de_formatter(0, " %"))
        ax.grid(axis="x")
        ax.grid(axis="y", visible=False)
        ax.set_xlabel("Veränderung der Fragen in %")
        ax.set_ylim(-0.6, yb[0] + 0.95)
        ax.set_title(f"{a} bis {b} ({label})", fontsize=8.5, loc="left", color=COLORS["gesamt"])
    axes[0].set_yticks(yb)
    axes[0].set_yticklabels([m[0] for m in mess], fontsize=7.5)
    axes[0].tick_params(axis="y", length=0)
    handles = [Patch(color=COLORS["grundlagen"]), Patch(color=COLORS["umgebung"])]
    names = ["Grundlagen", "Umgebung"]
    if any("paare" in d for _, d in mess):
        handles.append(Line2D([], [], color=COLORS["gesamt"], lw=1.0))
        names.append("95-%-Intervall (neue Messung)")
    fig.legend(handles, names, ncol=len(names), loc="lower center",
               bbox_to_anchor=(0.55, 0.97))  # fmt: skip
    return save_fig(fig, "F26_vorher_nachher")


# ----------------------------------------------------------------------------- F27
def make_f27() -> list[str]:
    apply_style()
    mess = _messwege()
    x = np.array(YEARS)
    pre = x <= config.BASE_YEAR
    fig, axes = plt.subplots(
        1, len(mess), figsize=(16 * CM, 6.4 * CM), sharey=True, gridspec_kw={"wspace": 0.2}
    )
    c = COLORS["umgebung"]
    titles = {  # zweizeilig, damit sich die Titel nebeneinander nicht berühren
        "Tags\n(Gruppen, AP07)": "Tags\n(AP07)",
        "Fragetext\n(SetFit, AP10)": "Fragetext\n(AP10)",
        "Fragetext, Referenz mit Tags\n(SetFit, D35)": "Fragetext, Referenz\nmit Tags (D35)",
    }
    top = 65.0
    for ax, (name, d) in zip(axes, mess, strict=True):
        if "gu" in d:  # neue Messung: korrigiert, mit Intervall
            sh = np.array([d["gu"][0][y] for y in YEARS]) * 100
            lo = np.array([d["gu"][1][y] for y in YEARS]) * 100
            hi = np.array([d["gu"][2][y] for y in YEARS]) * 100
            ax.fill_between(x, lo, hi, color=c, alpha=0.18, lw=0, zorder=1)
            title = "Text + Tags\n(" + ("Hauptmessung, D39" if d["haupt"] else "D39") + ")"
            top = max(top, float(hi.max()) + 8)
        else:
            sh = np.array([share_within_pair(d["U"][y], d["G"][y]) for y in YEARS])
            title = titles[name]
        span = (config.BASE_YEAR + 0.5 - (YEARS[0] - 0.5)) / len(YEARS)
        ax.axhspan(sh[pre].min(), sh[pre].max(), xmax=span, color=COLORS["trend_band"], lw=0,
                   zorder=0)  # fmt: skip
        main = x <= config.MAIN_POST_YEAR
        ax.plot(x[main], sh[main], color=c, marker="o", ms=3.5)
        tail = x >= config.MAIN_POST_YEAR
        ax.plot(x[tail], sh[tail], color=c, ls=":", lw=1.6)
        conf = np.isin(x, config.CONFIRM_YEARS)
        ax.plot(x[conf], sh[conf], ls="none", marker="o", ms=3.5, mfc="white", mec=c, mew=1.2)
        # Werte des Hauptvergleichs links oben über der flachen Linie vor 2022 (an den Punkten
        # und unten rechts überlappen sie mit Linie, Markern oder der ChatGPT-Linie)
        vals = [f"{yy}: {_de(sh[YEARS.index(yy)])} %"
                for yy in (config.BASE_YEAR, config.MAIN_POST_YEAR)]  # fmt: skip
        ax.text(0.05, 0.80, "\n".join(vals), transform=ax.transAxes, ha="left", va="top",
                fontsize=7, color=COLORS["gesamt"], linespacing=1.3)  # fmt: skip
        add_chatgpt_marker(ax, label=ax is axes[0])
        ax.set_title(title, fontsize=7 if len(mess) > 3 else 7.5, loc="left",
                     color=COLORS["gesamt"])  # fmt: skip
        ax.set_xticks([2015, 2018, 2022, 2026] if len(mess) <= 3 else [2015, 2022, 2026])
        ax.set_xlim(YEARS[0] - 0.5, YEARS[-1] + 0.5)
    axes[0].set_ylim(0, top)
    axes[0].yaxis.set_major_formatter(de_formatter(0, " %"))
    axes[0].set_ylabel("Umgebung, Anteil an\nGrundlagen + Umgebung")
    return save_fig(fig, "F27_anteil_umgebung_messwege")
