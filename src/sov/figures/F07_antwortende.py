"""F07: Antwortende 2008–2026 (AP14, Teil von TF1 Antwortverhalten).

Seit D34 (Leonardi-Teil gestrichen) nur zwei Felder, beide linear: Zahl der Antwortenden (A1)
und Antwortende je 100 Fragen; jeweils mit Trend 2015–2022 und Fortschreibung. Konzentration
(A4) und Kontinuität über Jahre (A5) entfallen im Paper.
"""

import matplotlib.pyplot as plt
import polars as pl

from sov import config
from sov.figures.common import (
    num_axis,
    pct_axis,
    plot_observed,
    plot_trend,
    shade_pre_trend,
)
from sov.plotting.style import COLORS, FULL, add_chatgpt_marker, apply_style, save_fig

NAME = "F07_antwortende"
PANELS = [
    ("answerers", "Antwortende (Konten mit ≥ 1 Antwort)"),
    ("answerers_per_100q", "Antwortende je 100 Fragen"),
]


def make() -> list[str]:
    apply_style()
    m = pl.read_csv(config.PROCESSED_DIR / "answerers_yearly.csv")
    fit = pl.read_csv(config.PROCESSED_DIR / "its_answerers.csv")
    fig, axes = plt.subplots(1, 2, figsize=FULL, sharex=True)
    for i, (ax, (metric, title)) in enumerate(zip(axes.flat, PANELS, strict=True)):
        share = metric in ("top_share_answers", "continuity")
        scale = 100 if share else 1
        s = m.filter(pl.col("metric") == metric).sort("year")
        shade_pre_trend(ax)
        plot_trend(ax, fit.filter(pl.col("metric") == metric).sort("year"), scale=scale)
        plot_observed(ax, s["year"].to_list(), s["value"].to_list(), COLORS["gesamt"],
                      scale=scale, ms=2.8, lw=1.5)  # fmt: skip
        if metric == "answerers":
            num_axis(ax)
            ax.set_ylim(0, None)
        elif share:
            pct_axis(ax)
            ax.set_ylim(0, 70)
        else:
            num_axis(ax)
            ax.set_ylim(0, 60)
        ax.set_title(title, loc="left", fontsize=8.5, color=COLORS["gesamt"])
        ax.set_xlim(2007.5, 2026.5)
        ax.set_xticks(range(2008, 2027, 3))
        add_chatgpt_marker(ax, label=(i == 0))
    fig.tight_layout(h_pad=1.6, w_pad=2)
    return save_fig(fig, NAME)
