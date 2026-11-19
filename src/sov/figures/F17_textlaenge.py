"""F17: Textlänge ohne Code (Median mit Interquartilsband) 2008–2026 (TF3, Pflicht).

Feld 1: alle klassischen Fragen mit Trend 2015–2022. Feld 2: je Gruppe Grundlagen/Umgebung
(Hauptauswertung, data/processed/group_metrics.csv aus AP07), 2015–2026.
"""

import matplotlib.pyplot as plt
import polars as pl

from sov import config
from sov.figures.common import (
    its_rows,
    metric_series,
    num_axis,
    plot_observed,
    plot_trend,
)
from sov.plotting.style import COLORS, FULL, add_chatgpt_marker, apply_style, save_fig, year_axis

NAME = "F17_textlaenge"
GROUP_COLOR = {"G": COLORS["grundlagen"], "U": COLORS["umgebung"]}
GROUP_NAME = {"G": "Grundlagen", "U": "Umgebung"}


def _panel_all(ax) -> None:
    years, med = metric_series("body_len_median")
    _, q25 = metric_series("body_len_q25")
    _, q75 = metric_series("body_len_q75")
    ax.fill_between(years, q25, q75, color="#e8e7e1", lw=0, zorder=1)
    plot_trend(ax, its_rows("body_len_median"), band=False)
    plot_observed(ax, years, med, COLORS["gesamt"], ms=2.8, lw=1.5)
    ax.annotate(
        "mittlere 50 %", (2012, q75[years.index(2012)]), xytext=(0, 4),
        textcoords="offset points", ha="center", va="bottom", fontsize=7,
        color=COLORS["ink2"],
    )  # fmt: skip
    ax.annotate(
        "Median", (2011, med[years.index(2011)]), xytext=(0, -5), textcoords="offset points",
        ha="center", va="top", fontsize=7, color=COLORS["gesamt"],
    )  # fmt: skip
    ax.annotate(
        "Trend\n2015–2022", (2026, its_rows("body_len_median")["expected"][-1]),
        xytext=(0, -5), textcoords="offset points", ha="right", va="top", fontsize=7,
        color=COLORS["ink2"],
    )  # fmt: skip
    ax.set_title("Alle klassischen Fragen", loc="left", fontsize=8.5, color=COLORS["gesamt"])
    year_axis(ax, 2008, 2026, 3)
    add_chatgpt_marker(ax)


def _panel_groups(ax) -> None:
    gm = pl.read_csv(config.PROCESSED_DIR / "group_metrics.csv").filter(
        pl.col("year") >= config.TREND_START
    )
    for g in ("G", "U"):
        s = gm.filter(pl.col("gruppe") == g).sort("year")
        ys = s["year"].to_list()
        ax.fill_between(ys, s["body_len_q25"], s["body_len_q75"], color=GROUP_COLOR[g],
                        alpha=0.12, lw=0, zorder=1)  # fmt: skip
        plot_observed(ax, ys, s["body_len_median"].to_list(), GROUP_COLOR[g], ms=2.8, lw=1.5)
        r = s.filter(pl.col("year") == 2018).row(0, named=True)
        ax.annotate(
            GROUP_NAME[g], (2018, r["body_len_median"]), xytext=(0, 6 if g == "U" else -6),
            textcoords="offset points", ha="center", va="bottom" if g == "U" else "top",
            fontsize=7.5, color=GROUP_COLOR[g],
        )  # fmt: skip
    n26 = gm.filter((pl.col("year") == 2026) & (pl.col("gruppe") == "U"))["n"].item()
    ax.annotate(
        f"2026: nur {n26} Umgebungsfragen", (2014.8, 60), ha="left", va="bottom", fontsize=6.5,
        color=COLORS["ink2"],
    )  # fmt: skip
    ax.set_title("Je Gruppe (Median und mittlere 50 %)", loc="left", fontsize=8.5,
                 color=COLORS["gesamt"])  # fmt: skip
    year_axis(ax, config.TREND_START, 2026, 2)
    add_chatgpt_marker(ax, label=False)


def make() -> list[str]:
    apply_style()
    fig, axes = plt.subplots(1, 2, figsize=FULL, sharey=True)
    _panel_all(axes[0])
    _panel_groups(axes[1])
    axes[0].set_ylim(0, 1600)
    num_axis(axes[0])
    axes[0].set_ylabel("Zeichen im Fragetext ohne Code")
    fig.tight_layout(w_pad=1.5)
    return save_fig(fig, NAME)
