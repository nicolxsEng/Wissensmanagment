"""F21: Rangverlauf der Tags, die 2015–2026 mindestens einmal unter den zehn häufigsten waren
(klassische Fragen, Synonyme zusammengeführt; optional). Farbe = Gruppe der Hauptauswertung,
grau = keine Gruppe (meist Sprachen, Sprachregel D25)."""

import json

import matplotlib.pyplot as plt
import polars as pl

from sov import config
from sov.plotting.style import CM, COLORS, add_chatgpt_marker, apply_style, save_fig, year_axis

P = config.PROCESSED_DIR
TOP = 10
SHOW = 12  # Ränge 11–12 noch sichtbar, darunter läuft die Linie aus dem Bild


def make() -> list[str]:
    apply_style()
    groups = json.loads((P / "groups.json").read_text())
    color = {t: COLORS["grundlagen"] for t in groups["G"]} | {
        t: COLORS["umgebung"] for t in groups["U"]
    }
    t = pl.read_csv(P / "top_tags_yearly.csv").filter(pl.col("year") >= config.TREND_START)
    tags = sorted(t.filter(pl.col("rank") <= TOP)["tag"].unique().to_list())
    fig, ax = plt.subplots(figsize=(16 * CM, 10 * CM))
    ys = list(range(config.TREND_START, 2027))
    rank = {(r["tag"], r["year"]): r["rank"] for r in t.iter_rows(named=True)}
    below = SHOW + 1  # alle Ränge > SHOW (auch außerhalb der 25 häufigsten) auf einer Zeile
    for tag in tags:
        c = color.get(tag, COLORS["sonstige"])
        rs = [min(rank.get((tag, y), 99), below) for y in ys]
        ax.plot(ys, rs, color=c, lw=1.3, zorder=3 if tag in color else 2, alpha=0.9)
        inside = [(y, r) for y, r in zip(ys, rs, strict=True) if r <= SHOW]
        ax.plot(*zip(*inside, strict=True), ls="none", marker="o", ms=2.5, color=c, zorder=4)
        for yr, side, ha in ((ys[0], -5, "right"), (ys[-1], 5, "left")):
            r = rs[ys.index(yr)]
            if r <= SHOW:
                ax.annotate(tag, (yr, r), xytext=(side, 0), textcoords="offset points", ha=ha,
                            va="center", fontsize=6.5, color=c)  # fmt: skip
    ax.set_ylim(below + 0.4, -0.3)
    ax.set_yticks([*range(1, SHOW + 1), below], [*map(str, range(1, SHOW + 1)), f"> {SHOW}"])
    ax.axhline(TOP + 0.5, color=COLORS["axis"], lw=0.8, ls=(0, (2, 2)), zorder=1)
    ax.set_ylabel("Rang nach Zahl der Fragen")
    year_axis(ax, config.TREND_START, 2026, 1)
    ax.set_xlim(config.TREND_START - 1.6, 2026 + 1.8)
    ax.tick_params(axis="x", labelsize=7)
    add_chatgpt_marker(ax)
    fig.tight_layout()
    return save_fig(fig, "F21_top_tags")
