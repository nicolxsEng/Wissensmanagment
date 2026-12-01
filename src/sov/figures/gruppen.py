"""F08–F13: Gruppenvergleich Grundlagen gegen Umgebung (AP07, TF2).

F08 Fragen je Gruppe absolut und Anteil (Pflicht)   F09 Anteile mit „keine Gruppe“ (Anhang)
F10 Permutationstest (Pflicht)                      F11 Veränderung je Tag in % (Pflicht)
F12 Vortrend gegen Veränderung je Tag               F13 Weglassen, Gegenproben, Placebo (Anhang)
F16 Anteil geschlossener Fragen je Gruppe (optional)
Seit D34 ohne Index (2022 = 100) und ohne Log-Skalen: absolute Zahlen, echte Anteile und
Veränderung in % bzw. Prozentpunkten (Feedback der Betreuerin).
Hauptauswertung = Gruppen der zweiten Tag-Runde (D25); Gegenproben nach D26.
"""

import json

import matplotlib.pyplot as plt
import numpy as np
import polars as pl

from sov import config
from sov.figures.common import num_axis, pct_axis, plot_observed, shade_pre_trend
from sov.groups import has_any
from sov.plotting.style import (
    COLORS,
    FULL,
    FULL_TALL,
    _de_number,
    add_chatgpt_marker,
    apply_style,
    label_line_end,
    save_fig,
    year_axis,
)

P = config.PROCESSED_DIR
GROUP_COLOR = {"G": COLORS["grundlagen"], "U": COLORS["umgebung"]}
GROUP_NAME = {"G": "Grundlagen", "U": "Umgebung"}
VARIANT_NAME = {
    "runde2": "Runde 2\n(Hauptauswertung)",
    "runde1": "Runde 1\n(Gegenprobe)",
    "kern": "Kern beider\nRunden",
}


def _index(variant: str = "runde2", population: str = "klassisch", mode: str = "beide"):
    gi = pl.read_csv(P / "group_index.csv")
    return gi.filter(
        (pl.col("variante") == variant)
        & (pl.col("population") == population)
        & (pl.col("zaehlung") == mode)
    ).sort("year")


def _de(x: float, d: int = 1, sign: bool = False) -> str:
    s = _de_number(x, d)
    return ("+" + s) if sign and x > 0 else s


# ----------------------------------------------------------------------------- F08
def make_f08() -> list[str]:
    """Fragen je Gruppe absolut (links) und als Anteil an allen Fragen (rechts), linear (D34)."""
    apply_style()
    gi = _index()
    fig, (a1, a2) = plt.subplots(1, 2, figsize=FULL)
    for g in ("G", "U"):
        s = gi.filter(pl.col("gruppe") == g)
        ys = s["year"].to_list()
        plot_observed(a1, ys, s["n_group"].to_list(), GROUP_COLOR[g], ms=2.6, lw=1.5)
        plot_observed(a2, ys, s["share"].to_list(), GROUP_COLOR[g], scale=100, ms=2.6, lw=1.5)
        b = s.filter(pl.col("year") == config.BASE_YEAR).row(0, named=True)
        m = s.filter(pl.col("year") == config.MAIN_POST_YEAR).row(0, named=True)
        ch = 100 * (m["n_group"] / b["n_group"] - 1)
        a1.annotate(
            f"{_de(ch, sign=True)} %", (m["year"], m["n_group"]), xytext=(4, 6),
            textcoords="offset points", ha="left", fontsize=7, color=GROUP_COLOR[g],
        )  # fmt: skip
        for ax, yr, val in (
            (a1, 2017, s.filter(pl.col("year") == 2017)["n_group"].item()),
            (a2, 2010, 100 * s.filter(pl.col("year") == 2010)["share"].item()),
        ):
            ax.annotate(
                GROUP_NAME[g],
                (yr, val),
                xytext=(0, 5),
                textcoords="offset points",
                ha="center",
                va="bottom",
                fontsize=7.5,
                color=GROUP_COLOR[g],
            )
    a1.set_title("Fragen je Gruppe (Anzahl)", loc="left", fontsize=8.5, color=COLORS["gesamt"])
    a2.set_title(
        "Anteil an allen Fragen des Oktobers", loc="left", fontsize=8.5, color=COLORS["gesamt"]
    )
    a1.set_ylim(0, 92_000)
    num_axis(a1)
    a2.set_ylim(0, 70)
    pct_axis(a2)
    for ax in (a1, a2):
        year_axis(ax, 2008, 2026, 3)
        add_chatgpt_marker(ax, label=ax is a1)
    fig.tight_layout(w_pad=1.5)
    return save_fig(fig, "F08_gruppen")


# ----------------------------------------------------------------------------- F09
def make_f09() -> list[str]:
    from sov.io import load_questions

    apply_style()
    groups = json.loads((P / "groups.json").read_text())
    q = load_questions(["year", "tags", "is_classic"]).filter("is_classic")
    none = (
        q.group_by("year")
        .agg(share=(~(has_any(groups["G"]) | has_any(groups["U"]))).mean())
        .sort("year")
    )
    gi = _index()
    fig, ax = plt.subplots(figsize=FULL)
    shade_pre_trend(ax)
    series = [
        ("G", gi.filter(pl.col("gruppe") == "G"), GROUP_COLOR["G"], "Grundlagen"),
        ("U", gi.filter(pl.col("gruppe") == "U"), GROUP_COLOR["U"], "Umgebung"),
        ("K", none, COLORS["sonstige"], "keine Gruppe"),
    ]
    for _k, s, color, name in series:
        plot_observed(ax, s["year"].to_list(), s["share"].to_list(), color, scale=100)
        last = s.row(-1, named=True)
        label_line_end(ax, last["year"], 100 * last["share"], name, color)
    pct_axis(ax)
    ax.set_ylim(0, 70)
    ax.set_ylabel("Anteil an allen Fragen")
    year_axis(ax, 2008, 2026, 2)
    ax.set_xlim(2007.5, 2028.3)
    add_chatgpt_marker(ax)
    fig.tight_layout()
    return save_fig(fig, "F09_anteile_gruppen")


# ----------------------------------------------------------------------------- F10
def make_f10() -> list[str]:
    apply_style()
    draws = pl.read_parquet(P / "permutation_draws.parquet").filter(pl.col("variante") == "runde2")
    perm = pl.read_csv(P / "permutation.csv").filter(pl.col("variante") == "runde2")
    fig, axes = plt.subplots(2, 2, figsize=FULL_TALL)
    for ax, y in zip(axes.flat, config.POST_YEARS, strict=True):
        d = draws.filter(pl.col("year") == y)["abstand_pp"].to_numpy()
        d = d[np.isfinite(d)]
        r = perm.filter(pl.col("year") == y).row(0, named=True)
        lo, hi = np.quantile(d, [0.001, 0.999])
        lo, hi = min(lo, r["beobachtet_pp"]), max(hi, r["beobachtet_pp"])
        bins = np.linspace(lo, hi, 60)
        ax.hist(np.clip(d, lo, hi), bins=bins, color=COLORS["trend_band"], lw=0, zorder=2)
        ax.axvline(r["q95_zufall_pp"], color=COLORS["ink2"], lw=0.8, ls=(0, (2, 2)), zorder=3)
        ax.axvline(r["beobachtet_pp"], color=COLORS["umgebung"], lw=1.8, zorder=4)
        ax.annotate(
            f"beobachtet {_de(r['beobachtet_pp'], sign=True)} Pp.\np = {_de_number(r['p'], 3)}",
            xy=(r["beobachtet_pp"], 1),
            xycoords=("data", "axes fraction"),
            xytext=(-4, -2),
            textcoords="offset points",
            ha="right",
            va="top",
            fontsize=7.5,
            color=COLORS["umgebung"],
            bbox={"fc": "white", "ec": "none", "pad": 1.0},
            zorder=5,
        )
        ax.set_title(
            f"Oktober {y}" + (" (nur Bestätigung)" if y in config.CONFIRM_YEARS else ""),
            loc="left",
            fontsize=8.5,
            color=COLORS["gesamt"],
        )
        ax.set_yticks([])
        ax.grid(False)
        ax.spines["left"].set_visible(False)
        dec = 2 if hi - lo < 1.5 else 1 if hi - lo < 4 else 0
        ax.xaxis.set_major_formatter(
            plt.FuncFormatter(
                lambda v, _p, dec=dec: ("+" if round(v, dec) > 0 else "") + _de_number(v, dec)
            )
        )
    axes[0, 0].annotate(
        "95 % der Zufallsgruppen\nliegen links davon",
        xy=(perm.filter(pl.col("year") == 2023)["q95_zufall_pp"].item(), 0.55),
        xycoords=("data", "axes fraction"),
        xytext=(-4, 0),
        textcoords="offset points",
        ha="right",
        fontsize=7,
        color=COLORS["ink2"],
    )
    fig.supxlabel(
        f"Veränderung Umgebung − Veränderung Grundlagen seit {config.BASE_YEAR} in Prozentpunkten "
        "(10.000 Zufallsgruppen gleicher Größe)",
        fontsize=8.5,
        color=COLORS["ink2"],
    )
    fig.tight_layout(h_pad=1.6, w_pad=2)
    return save_fig(fig, "F10_permutation")


# ----------------------------------------------------------------------------- F11
def _tag_change() -> pl.DataFrame:
    """Veränderung der Fragen je Tag in % (2022 → 2024 und Vortrend 2019 → 2022), D34."""
    ts = pl.read_csv(P / "tag_shift.csv").filter(pl.col("gruppe_runde2").is_in(["G", "U"]))
    return ts.with_columns(
        aenderung=(pl.col("n_2024") / pl.col("n_2022") - 1) * 100,
        vor=pl.when(pl.col("n_2019") > 0)
        .then((pl.col("n_2022") / pl.col("n_2019") - 1) * 100)
        .otherwise(None),
    )


def _total_change(a: int, b: int) -> float:
    from sov.figures.common import metric_series

    years, n = metric_series("n_questions")
    return 100 * (n[years.index(b)] / n[years.index(a)] - 1)


def make_f11() -> list[str]:
    apply_style()
    ts = _tag_change().sort("aenderung").with_row_index("rang", offset=1)
    total = _total_change(config.BASE_YEAR, config.MAIN_POST_YEAR)
    fig, ax = plt.subplots(figsize=FULL)
    ax.axhline(total, color=COLORS["ink2"], lw=0.8, ls=(0, (3, 2)), zorder=1)
    ax.axhline(0, color=COLORS["axis"], lw=0.8, zorder=1)
    for g in ("G", "U"):
        s = ts.filter(pl.col("gruppe_runde2") == g)
        med = _de(s["aenderung"].median(), 0)
        ax.scatter(s["rang"], s["aenderung"], s=14 if g == "U" else 8, color=GROUP_COLOR[g],
                   lw=0, zorder=3 if g == "U" else 2,
                   label=f"{GROUP_NAME[g]} ({s.height} Tags, Median {med} %)")  # fmt: skip
    offsets = {"azure": (-4, 4, "right"), "docker": (0, 6, "center"),
               "heroku": (4, 6, "left"), ".net-6.0": (5, -9, "left")}  # fmt: skip
    for t, (dx, dy, ha) in offsets.items():
        r = ts.filter(pl.col("tag") == t)
        if r.height:
            r = r.row(0, named=True)
            ax.annotate(t, (r["rang"], r["aenderung"]), xytext=(dx, dy),
                        textcoords="offset points", ha=ha, fontsize=6.5,
                        color=GROUP_COLOR[r["gruppe_runde2"]])  # fmt: skip
    ax.annotate(
        f"alle Fragen: {_de(total, 0)} %", xy=(0.01, total), xycoords=("axes fraction", "data"),
        xytext=(0, 3), textcoords="offset points", fontsize=7, color=COLORS["ink2"],
    )  # fmt: skip
    ax.set_ylim(-100, max(10.0, float(ts["aenderung"].max()) + 5))
    ax.set_xlim(0, ts.height + 1)
    ax.set_xticks([])
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _p: f"{_de(v, 0, sign=True)} %"))
    ax.set_xlabel("Tags, sortiert nach Veränderung")
    ax.set_ylabel(f"Fragen je Tag, Veränderung {config.BASE_YEAR} bis {config.MAIN_POST_YEAR}")
    ax.legend(loc="upper left", markerscale=1.4)
    fig.tight_layout()
    return save_fig(fig, "F11_veraenderung_tags")


# ----------------------------------------------------------------------------- F12
def make_f12() -> list[str]:
    apply_style()
    ts = _tag_change().filter(pl.col("vor").is_not_null())
    fig, ax = plt.subplots(figsize=(FULL[0] * 0.7, FULL[1] * 1.2))
    ax.axhline(_total_change(config.BASE_YEAR, config.MAIN_POST_YEAR), color=COLORS["axis"],
               lw=0.8, ls=(0, (3, 2)), zorder=1)  # fmt: skip
    ax.axvline(_total_change(config.PLACEBO_BASE_YEAR, config.BASE_YEAR), color=COLORS["axis"],
               lw=0.8, ls=(0, (3, 2)), zorder=1)  # fmt: skip
    for g in ("G", "U"):
        s = ts.filter(pl.col("gruppe_runde2") == g)
        ax.scatter(s["vor"], s["aenderung"], s=16 if g == "U" else 10, color=GROUP_COLOR[g],
                   alpha=0.85, lw=0, zorder=3 if g == "U" else 2, label=GROUP_NAME[g])  # fmt: skip
    ax.grid(True, axis="both")
    fmt = plt.FuncFormatter(lambda v, _p: f"{_de(v, 0, sign=True)} %")
    ax.xaxis.set_major_formatter(fmt)
    ax.yaxis.set_major_formatter(fmt)
    ax.set_xlim(-100, min(300.0, float(ts["vor"].max()) + 10))
    ax.xaxis.set_major_locator(plt.MultipleLocator(100))
    ax.set_ylim(-100, max(10.0, float(ts["aenderung"].max()) + 5))
    ax.set_xlabel(f"Vortrend: Veränderung {config.PLACEBO_BASE_YEAR} bis {config.BASE_YEAR}")
    ax.set_ylabel(f"Veränderung {config.BASE_YEAR} bis {config.MAIN_POST_YEAR}")
    ax.legend(loc="upper right")
    rho = np.corrcoef(ts["vor"], ts["aenderung"])[0, 1]
    ax.annotate(f"Korrelation: {_de_number(rho, 2)}; gestrichelt = alle Fragen",
                xy=(0.98, 0.03), xycoords="axes fraction", ha="right", fontsize=7,
                color=COLORS["ink2"])  # fmt: skip
    fig.tight_layout()
    return save_fig(fig, "F12_vortrend")


# ----------------------------------------------------------------------------- F13
def make_f13() -> list[str]:
    apply_style()
    loo = pl.read_csv(P / "leave_one_out.csv")
    placebo = pl.read_csv(P / "placebo.csv")
    variants = list(VARIANT_NAME)
    fig, (a1, a2) = plt.subplots(
        1, 2, figsize=FULL_TALL[:1] + (8.5 / 2.54,), gridspec_kw={"width_ratios": [3, 2]}
    )
    ys = np.arange(len(variants))[::-1]
    marks = [
        ("klassisch", "beide", "o", "Hauptrechnung", COLORS["gesamt"]),
        ("klassisch", "nur_eine", "s", "nur Fragen einer Gruppe", COLORS["ink2"]),
        ("score_ge_1", "beide", "D", "nur Fragen mit Score ≥ 1", COLORS["drittes"]),
    ]
    for y, v in zip(ys, variants, strict=True):
        d = loo.filter(pl.col("variante") == v)["abstand_pp"]
        a1.plot([d.min(), d.max()], [y, y], color=COLORS["trend_band"], lw=6,
                solid_capstyle="butt", zorder=1)  # fmt: skip
        for k, (pop, mode, m, name, c) in enumerate(marks):
            s = _index(v, pop, mode)
            nb = s.filter(pl.col("year") == config.BASE_YEAR)["n_total"][0]
            ny = s.filter(pl.col("year") == config.MAIN_POST_YEAR)["n_total"][0]
            val = (ny / nb) * (
                s.filter((pl.col("gruppe") == "U") & (pl.col("year") == config.MAIN_POST_YEAR))[
                    "index"
                ].item()
                - s.filter((pl.col("gruppe") == "G") & (pl.col("year") == config.MAIN_POST_YEAR))[
                    "index"
                ].item()
            )
            a1.plot(val, y + (0, 0.25, -0.25)[k], marker=m, ms=4.5, color=c, ls="none", zorder=3,
                    label=name if y == ys[0] else None)  # fmt: skip
    a1.axvline(0, color=COLORS["ink2"], lw=0.8)
    a1.set_yticks(ys, [VARIANT_NAME[v] for v in variants])
    a1.set_xlabel(f"Veränderung U − G {config.BASE_YEAR} bis {config.MAIN_POST_YEAR} (Pp.)")
    a1.set_title(
        "Gegenproben; grauer Balken = Spanne beim\nWeglassen jeweils eines Tags",
        loc="left",
        fontsize=8.5,
        color=COLORS["gesamt"],
    )
    a1.grid(True, axis="x")
    a1.grid(False, axis="y")
    for y, v in zip(ys, variants, strict=True):
        r = placebo.filter(pl.col("variante") == v).row(0, named=True)
        a2.plot([r["median_zufall_pp"], r["q95_zufall_pp"]], [y, y], color=COLORS["trend_band"],
                lw=6, solid_capstyle="butt", zorder=1)  # fmt: skip
        a2.plot(r["beobachtet_pp"], y, marker="o", ms=4.5, color=COLORS["gesamt"], zorder=3)
    a2.axvline(0, color=COLORS["ink2"], lw=0.8)
    a2.set_yticks(ys, [""] * len(ys))
    pb, pc = config.PLACEBO_BASE_YEAR, config.PLACEBO_COMPARE_YEAR
    a2.set_xlabel(f"Veränderung U − G {pb} bis {pc} (Pp.)")
    a2.set_title(
        "Placebo vor ChatGPT; Balken = Median bis\n95 % der Zufallsgruppen",
        loc="left",
        fontsize=8.5,
        color=COLORS["gesamt"],
    )
    a2.grid(True, axis="x")
    a2.grid(False, axis="y")
    lim = max(abs(loo["abstand_pp"].min()), loo["abstand_pp"].max()) * 1.15
    a1.set_xlim(-3, lim)
    pl_ = placebo.select("beobachtet_pp", "median_zufall_pp", "q95_zufall_pp").to_numpy()
    a2.set_xlim(min(-5.0, float(pl_.min()) - 3), float(pl_.max()) + 5)
    for a in (a1, a2):
        a.set_ylim(-0.6, len(variants) - 0.4)
        a.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _p: _de(v, 1 if v % 1 else 0)))
    fig.legend(*a1.get_legend_handles_labels(), loc="lower center", ncol=3, fontsize=7.5,
               bbox_to_anchor=(0.5, -0.02))  # fmt: skip
    fig.tight_layout(w_pad=2, rect=(0, 0.07, 1, 1))
    return save_fig(fig, "F13_robustheit")


def make_f16() -> list[str]:
    """Anteil heute geschlossener Fragen je Gruppe 2015–2026 (optional; group_metrics.csv)."""
    apply_style()
    gm = pl.read_csv(P / "group_metrics.csv").filter(pl.col("year") >= config.TREND_START)
    fig, ax = plt.subplots(figsize=FULL)
    for g in ("G", "U"):
        s = gm.filter(pl.col("gruppe") == g).sort("year")
        plot_observed(ax, s["year"].to_list(), (s["closed_share"] * 100).to_list(),
                      GROUP_COLOR[g])  # fmt: skip
        r = s.filter(pl.col("year") == 2017).row(0, named=True)
        ax.annotate(GROUP_NAME[g], (2017, r["closed_share"] * 100), xytext=(0, 5),
                    textcoords="offset points", ha="center", va="bottom", fontsize=7.5,
                    color=GROUP_COLOR[g])  # fmt: skip
    n26 = gm.filter((pl.col("year") == 2026) & (pl.col("gruppe") == "U"))["n"].item()
    ax.annotate(f"2026: nur {n26} Umgebungsfragen", (2026, 1), ha="right", va="bottom",
                fontsize=6.5, color=COLORS["ink2"])  # fmt: skip
    ax.set_ylim(0, None)
    pct_axis(ax)
    ax.set_ylabel("Heute geschlossene Fragen")
    year_axis(ax, config.TREND_START, 2026, 1)
    add_chatgpt_marker(ax)
    fig.tight_layout()
    return save_fig(fig, "F16_geschlossen_gruppen")
