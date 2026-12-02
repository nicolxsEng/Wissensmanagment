"""F25–F27: Abbildungen, die TF2 direkt beantworten (Anteile Grundlagen/Umgebung im Verlauf).

F25 Zusammensetzung aller Fragen 2015–2026 nach Fragetext (AP10, alle Fragen gezählt, D36):
    oben Anzahl je Kategorie (Balkenhöhe = alle klassischen Fragen), unten Anteil in %,
    Strich = Grenze G/U nach Korrektur (Forman 2008)
F26 Vorher/nachher: Veränderung der Fragen je Gruppe in %, 2019 → 2021 (Placebo, vor ChatGPT)
    gegen 2022 → 2024, für alle drei Messwege
F27 Anteil Umgebung an Grundlagen + Umgebung je Messweg (Small Multiples, gleiche Achse),
    graues Band = Spannweite 2015–2022
"""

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


def _messwege() -> list[tuple[str, dict]]:
    return [
        ("Tags\n(Hauptmessung)", _tag_counts()),
        ("Fragetext\n(SetFit, AP10)", _text_counts("ap10")),
        ("Fragetext, Referenz mit Tags\n(SetFit, D35)", _text_counts("d35")),
    ]


def _de(x: float, d: int = 0, sign: bool = False) -> str:
    s = _de_number(x, d)
    return ("+" + s) if sign and x > 0 else s


# ----------------------------------------------------------------------------- F25
def make_f25() -> list[str]:
    apply_style()
    raw = _text_counts("ap10")
    adj = _text_counts("ap10", "n_adjusted")
    x = np.array(YEARS)
    G, U, S = (np.array([raw[k][y] for y in YEARS], dtype=float) for k in ("G", "U", "S"))
    N = G + U + S
    g_adj = np.array([adj["G"][y] for y in YEARS]) / N * 100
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
    a1.text(
        config.BASE_YEAR + 0.9, N.max() * 0.8,
        f"{config.BASE_YEAR} bis {config.MAIN_POST_YEAR}:\n"
        f"Grundlagen {_de(pct_change(G[p], G[b]))} %\n"
        f"Umgebung {_de(pct_change(U[p], U[b]))} %",
        fontsize=7.5, color=COLORS["ink2"], va="center",
    )  # fmt: skip

    # unten: Anteil
    stack(a2, (G / N * 100, U / N * 100, S / N * 100))
    a2.hlines(g_adj, x - 0.36, x + 0.36, color=COLORS["gesamt"], lw=1.4, zorder=4)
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
    fig.legend(handles, [NAME[k] for k in ("G", "U", "S")] + ["Grenze G/U korrigiert"],
               ncol=4, loc="lower center", bbox_to_anchor=(0.5, 0.9))  # fmt: skip
    return save_fig(fig, "F25_zusammensetzung")


# ----------------------------------------------------------------------------- F26
def make_f26() -> list[str]:
    apply_style()
    mess = _messwege()
    alle = _tag_counts()["alle"]
    periods = [
        (config.PLACEBO_BASE_YEAR, config.PLACEBO_COMPARE_YEAR, "vor ChatGPT"),
        (config.BASE_YEAR, config.MAIN_POST_YEAR, "nach ChatGPT"),
    ]
    fig, axes = plt.subplots(
        1, 2, figsize=(16 * CM, 7.4 * CM), sharey=True, gridspec_kw={"wspace": 0.08}
    )
    yb = np.arange(len(mess))[::-1].astype(float)
    h = 0.34
    bb = dict(boxstyle="square,pad=0.1", fc="white", ec="none")
    for ax, (a, b, label) in zip(axes, periods, strict=True):
        for yi, (_, d) in zip(yb, mess, strict=True):
            g, u = pct_change(d["G"][b], d["G"][a]), pct_change(d["U"][b], d["U"][a])
            for v, off, k in ((g, h / 2, "G"), (u, -h / 2, "U")):
                ax.barh(yi + off, v, height=h, color=COLORS[KAT[k]])
                ax.text(v - 1.5, yi + off, _de(v) + " %", va="center", ha="right", fontsize=7,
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
    fig.legend([Patch(color=COLORS["grundlagen"]), Patch(color=COLORS["umgebung"])],
               ["Grundlagen", "Umgebung"], ncol=2, loc="lower center",
               bbox_to_anchor=(0.55, 0.97))  # fmt: skip
    return save_fig(fig, "F26_vorher_nachher")


# ----------------------------------------------------------------------------- F27
def make_f27() -> list[str]:
    apply_style()
    mess = _messwege()
    x = np.array(YEARS)
    pre = x <= config.BASE_YEAR
    fig, axes = plt.subplots(
        1, 3, figsize=(16 * CM, 6.4 * CM), sharey=True, gridspec_kw={"wspace": 0.2}
    )
    c = COLORS["umgebung"]
    titles = ["Tags (Hauptmessung)", "Fragetext (AP10)", "Fragetext mit Tags (D35)"]
    for ax, title, (_, d) in zip(axes, titles, mess, strict=True):
        sh = np.array([share_within_pair(d["U"][y], d["G"][y]) for y in YEARS])
        span = (config.BASE_YEAR + 0.5 - (YEARS[0] - 0.5)) / len(YEARS)
        ax.axhspan(sh[pre].min(), sh[pre].max(), xmax=span, color=COLORS["trend_band"], lw=0,
                   zorder=0)  # fmt: skip
        main = x <= config.MAIN_POST_YEAR
        ax.plot(x[main], sh[main], color=c, marker="o", ms=3.5)
        tail = x >= config.MAIN_POST_YEAR
        ax.plot(x[tail], sh[tail], color=c, ls=":", lw=1.6)
        conf = np.isin(x, config.CONFIRM_YEARS)
        ax.plot(x[conf], sh[conf], ls="none", marker="o", ms=3.5, mfc="white", mec=c, mew=1.2)
        for yy, dx, dy, ha in ((config.BASE_YEAR, -3, -11, "right"),
                               (config.MAIN_POST_YEAR, 0, 6, "center")):  # fmt: skip
            v = sh[YEARS.index(yy)]
            ax.annotate(_de(v) + " %", (yy, v), xytext=(dx, dy), textcoords="offset points",
                        ha=ha, fontsize=7, color=COLORS["gesamt"])  # fmt: skip
        add_chatgpt_marker(ax, label=ax is axes[0])
        ax.set_title(title, fontsize=7.5, loc="left", color=COLORS["gesamt"])
        ax.set_xticks([2015, 2018, 2022, 2026])
        ax.set_xlim(YEARS[0] - 0.5, YEARS[-1] + 0.5)
    axes[0].set_ylim(0, 65)
    axes[0].yaxis.set_major_formatter(de_formatter(0, " %"))
    axes[0].set_ylabel("Umgebung, Anteil an\nGrundlagen + Umgebung")
    return save_fig(fig, "F27_anteil_umgebung_messwege")
