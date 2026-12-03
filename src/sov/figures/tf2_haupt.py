"""F29, F30: Abbildungen der neuen TF2-Messung (D39, AP20–AP23).

F29 Abweichung des gewählten Klassifikators von der Panel-Mehrheit auf der Prüfmenge: gesamt,
    je Zeitraum, einstimmig/Grenzfall, sicher/unsicher, Länge (Punkte mit 95-%-Wilson-Intervall)
F30 Zerlegung der Veränderung des U-Anteils (2019 → 2021, 2022 → 2024) in „zwischen den Tags“
    und „innerhalb der Tags“ (Kitagawa); rechts U-Anteil 2022 und 2024 der 20 häufigsten Tags
"""

import json

import matplotlib.pyplot as plt
import numpy as np
import polars as pl
from matplotlib.lines import Line2D

from sov import config
from sov.plotting.style import CM, COLORS, _de_number, apply_style, de_formatter, save_fig

P = config.PROCESSED_DIR
OUT = config.TF2_DIR


def _de(x: float, d: int = 0, sign: bool = False) -> str:
    s = _de_number(x, d)
    return ("+" + s) if sign and x > 0 else s


# ----------------------------------------------------------------------------- F29
def make_f29() -> list[str]:
    apply_style()
    fe = json.loads((OUT / "fehler.json").read_text(encoding="utf-8"))
    b = fe["je_kandidat"][fe["gewinner"]]
    groups = [("Alle Prüffragen", [("alle", b["gesamt"])])]
    groups.append(("Zeitraum", [(r["gruppe"], r) for r in b["zeitraum"]]))
    groups.append(("Panel", [({"3:0": "einstimmig", "2:1": "Grenzfall (2:1)"}[r["gruppe"]], r)
                             for r in b["sicherheit"]]))  # fmt: skip
    groups.append(("Klassifikator", [(r["gruppe"], r) for r in b["sicher"]]))
    groups.append(("Länge (Fünftel)", [({"Q1": "kürzestes", "Q5": "längstes"}.get(
        r["gruppe"], r["gruppe"]), r) for r in b["laenge"]]))  # fmt: skip
    rows, heads, y = [], [], 0.0
    for title, items in groups:
        heads.append((y, title))
        y -= 0.9
        for name, r in items:
            rows.append((y, name, r))
            y -= 1
        y -= 0.4
    fig, ax = plt.subplots(figsize=(16 * CM, 9.5 * CM))
    base = b["gesamt"]["anteil"] * 100
    ax.axvline(base, color=COLORS["axis"], lw=0.9, ls=(0, (2, 2)), zorder=0)
    for yy, name, r in rows:
        p, lo, hi = (100 * r[k] for k in ("anteil", "ci_low", "ci_high"))
        c = COLORS["umgebung"] if name in ("Grenzfall (2:1)", "unsicher") else COLORS["gesamt"]
        ax.plot([lo, hi], [yy, yy], color=c, lw=1.4, solid_capstyle="butt")
        ax.plot(p, yy, "o", color=c, ms=4.5)
        ax.text(hi + 1.2, yy, f"{_de(p)} % (n = {_de(r['n'])})", va="center", fontsize=7,
                color=COLORS["ink2"], bbox={"fc": "white", "ec": "none", "pad": 0.3})  # fmt: skip
    for yy, title in heads:  # Überschriften rechtsbündig über den Zeilennamen
        ax.annotate(title, xy=(0, yy), xycoords=ax.get_yaxis_transform(), xytext=(-3.5, 0),
                    textcoords="offset points", va="center", ha="right", fontsize=7.5,
                    fontweight="bold", color=COLORS["gesamt"], annotation_clip=False)  # fmt: skip
    ax.set_yticks([r[0] for r in rows])
    ax.set_yticklabels([r[1] for r in rows], fontsize=7.5)
    ax.tick_params(axis="y", length=0)
    ax.set_xlim(0, max(100 * r[2]["ci_high"] for r in rows) + 16)
    ax.set_ylim(y + 0.6, 0.6)
    ax.xaxis.set_major_formatter(de_formatter(0, " %"))
    ax.set_xlabel("Abweichung von der Panel-Mehrheit (95-%-Intervall)")
    ax.grid(axis="y", visible=False)
    fig.subplots_adjust(left=0.17)
    return save_fig(fig, "F29_abweichung_pruefmenge")


# ----------------------------------------------------------------------------- F30
def make_f30() -> list[str]:
    apply_style()
    z = pl.read_csv(P / "tf2_zerlegung.csv").filter(pl.col("art") == "tags")
    top = pl.read_csv(P / "tf2_tags_top.csv")
    a, b = config.BASE_YEAR, config.MAIN_POST_YEAR
    pairs = [("placebo", f"{config.PLACEBO_BASE_YEAR} → {config.PLACEBO_COMPARE_YEAR}"),
             ("haupt", f"{a} → {b}")]  # fmt: skip
    grid = {"width_ratios": [1, 1.25], "wspace": 0.55}
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(16 * CM, 9.5 * CM), gridspec_kw=grid)
    # links: Zerlegung
    parts = [("gesamt", "Veränderung gesamt", COLORS["gesamt"]),
             ("zwischen", "zwischen den Tags", COLORS["sonstige"]),
             ("innerhalb", "innerhalb der Tags", COLORS["umgebung"])]  # fmt: skip
    h = 0.24
    for i, (key, _label) in enumerate(pairs):
        for j, (teil, _, c) in enumerate(parts):
            v = z.filter((pl.col("vergleich") == key) & (pl.col("teil") == teil))["pp"].item()
            yy = -i - (j - 1) * h
            a1.barh(yy, v, height=h * 0.9, color=c)
            a1.text(v + (0.25 if v >= 0 else -0.25), yy, _de(v, 1, sign=True), va="center",
                    ha="left" if v >= 0 else "right", fontsize=7, color=COLORS["ink2"])  # fmt: skip
    a1.set_yticks([0, -1])
    a1.set_yticklabels([p[1] for p in pairs], fontsize=7.5)
    a1.tick_params(axis="y", length=0)
    a1.axvline(0, color=COLORS["axis"], lw=0.8)
    lim = max(abs(v) for v in z["pp"].to_list()) * 1.5 + 1
    a1.set_xlim(-lim, lim)
    a1.xaxis.set_major_formatter(de_formatter(0))
    a1.set_xlabel("Veränderung des U-Anteils in Pp.")
    a1.grid(axis="y", visible=False)
    a1.legend([Line2D([], [], color=c, lw=6) for _, _, c in parts], [p[1] for p in parts],
              loc="lower center", bbox_to_anchor=(0.5, 1.0), fontsize=7, ncol=1,
              frameon=False)  # fmt: skip
    # rechts: U-Anteil der 20 häufigsten Tags
    t = top.pivot(on="year", index="tag", values="anteil_u")
    t = t.sort(str(a))
    yy = np.arange(t.height)
    va, vb = t[str(a)].to_numpy() * 100, t[str(b)].to_numpy() * 100
    a2.hlines(yy, np.minimum(va, vb), np.maximum(va, vb), color=COLORS["axis"], lw=1.2)
    a2.plot(va, yy, "o", ms=4, mfc="white", mec=COLORS["umgebung"], mew=1.2, label=str(a))
    a2.plot(vb, yy, "o", ms=4, color=COLORS["umgebung"], label=str(b))
    a2.set_yticks(yy)
    a2.set_yticklabels(t["tag"].to_list(), fontsize=6.5)
    a2.tick_params(axis="y", length=0)
    a2.xaxis.set_major_formatter(de_formatter(0, " %"))
    a2.set_xlabel("Anteil Umgebung an den Fragen des Tags")
    a2.set_xlim(0, 100)
    a2.grid(axis="y", visible=False)
    a2.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, fontsize=7, frameon=False)
    return save_fig(fig, "F30_zerlegung_tags")
