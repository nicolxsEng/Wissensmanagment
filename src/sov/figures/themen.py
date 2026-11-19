"""F19, F20: Themen der Fragetitel (AP11, TF3). Nur ein Hinweis: Das Kriterium ≥ 80 % bestätigte
Themen ist nicht erfüllt (1 von 30, D28); bestätigte Themen sind fett, die übrigen mit
„nicht bestätigt“ gekennzeichnet (Fußnote im Bild).

F19 Themenanteile je Jahr 2015–2026 (Heatmap, sortiert nach Veränderung)
F20 Veränderung der Anteile: Mittel 2015–2022 gegen 2023–2026 (divergierende Balken)
Je Jahr gleich viele Titel (Anzahl klassischer Fragen 2026, plan.md AP11).
"""

import matplotlib.pyplot as plt
import numpy as np
import polars as pl
from matplotlib.colors import LinearSegmentedColormap

from sov import config
from sov.plotting.style import (
    CM,
    COLORS,
    DIVERGING,
    SEQUENTIAL,
    _de_number,
    apply_style,
    save_fig,
)

P = config.PROCESSED_DIR
NOTE = (
    "Hinweis: nur {k} von {n} Themen von beiden Modellen bestätigt (fett, ≥ 8/10 passende "
    "Titel); Namen vergab ein Sprachmodell."
)


def _topics() -> pl.DataFrame:
    """Themen sortiert nach Veränderung (größter Zuwachs oben)."""
    t = pl.read_csv(config.RESULTS_DIR / "topics" / "themen_bertopic.csv")
    return t.sort("diff", descending=True)


def _label(r: dict) -> str:
    return f"{r['code']} {r['name']}"


def _style_labels(ax, rows: list[dict]) -> None:
    for tick, r in zip(ax.get_yticklabels(), rows, strict=True):
        if r["bestanden"]:
            tick.set_fontweight("bold")
            tick.set_color(COLORS["gesamt"])
        else:
            tick.set_color(COLORS["ink2"])


def make_f19() -> list[str]:
    apply_style()
    topics = _topics()
    rows = topics.to_dicts()
    sh = pl.read_csv(P / "topic_shares.csv")
    years = sorted(sh["year"].unique().to_list())
    lookup = {(r["code"], r["year"]): r["share"] for r in sh.iter_rows(named=True)}
    mat = np.array([[lookup.get((r["code"], y), 0.0) * 100 for y in years] for r in rows])
    fig, ax = plt.subplots(figsize=(16 * CM, 16 * CM))
    cmap = LinearSegmentedColormap.from_list("seq", ["#ffffff", *SEQUENTIAL])
    im = ax.imshow(mat, aspect="auto", cmap=cmap, vmin=0, vmax=float(np.ceil(mat.max())))
    ax.set_xticks(range(len(years)), [str(y) for y in years], fontsize=7)
    ax.set_yticks(range(len(rows)), [_label(r) for r in rows], fontsize=7)
    _style_labels(ax, rows)
    ax.axvline(years.index(config.BASE_YEAR) + 0.5, color=COLORS["gesamt"], lw=1.0, ls=(0, (3, 2)))
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.grid(False)
    cb = fig.colorbar(im, ax=ax, fraction=0.03, pad=0.02)
    cb.set_label("Anteil der Titel des Jahres in %", fontsize=7)
    cb.ax.tick_params(labelsize=7)
    cb.ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _p: _de_number(v, 0)))
    cb.outline.set_visible(False)
    k = int(topics["bestanden"].sum())
    fig.text(0.01, 0.005, NOTE.format(k=k, n=len(rows)), fontsize=6.5, color=COLORS["ink2"])
    fig.tight_layout(rect=(0, 0.02, 1, 1))
    return save_fig(fig, "F19_themen_heatmap")


def make_f20() -> list[str]:
    apply_style()
    topics = _topics().sort("diff")  # größter Zuwachs oben im Balkendiagramm
    rows = topics.to_dicts()
    d = topics["diff"].to_numpy() * 100
    fig, ax = plt.subplots(figsize=(16 * CM, 14 * CM))
    colors = [DIVERGING["pos"] if v > 0 else DIVERGING["neg"] for v in d]
    y = np.arange(len(rows))
    ax.barh(y, d, color=colors, height=0.7, zorder=2)
    ax.axvline(0, color=COLORS["gesamt"], lw=0.8, zorder=3)
    ax.set_yticks(y, [_label(r) for r in rows], fontsize=7)
    _style_labels(ax, rows)
    for yi, v in zip(y, d, strict=True):
        ax.annotate(
            _de_number(v, 1).replace("-", "−") if v < 0 else "+" + _de_number(v, 1),
            (v, yi), xytext=(3 if v >= 0 else -3, 0), textcoords="offset points",
            ha="left" if v >= 0 else "right", va="center", fontsize=6.5,
            color=COLORS["ink2"],
        )  # fmt: skip
    lim = float(np.ceil(np.abs(d).max())) + 1
    ax.set_xlim(-lim, lim)
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _p: _de_number(v, 0)))
    ax.set_xlabel("Veränderung des Anteils in Prozentpunkten, 2023–2026 gegen 2015–2022")
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="y", visible=False)
    k = int(topics["bestanden"].sum())
    fig.text(0.01, 0.005, NOTE.format(k=k, n=len(rows)), fontsize=6.5, color=COLORS["ink2"])
    fig.tight_layout(rect=(0, 0.02, 1, 1))
    return save_fig(fig, "F20_themen_veraenderung")
