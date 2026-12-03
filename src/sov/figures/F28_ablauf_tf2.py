"""F28: Ablaufdiagramm TF2 – drei Messwege von allen klassischen Fragen bis zur Zählung (AP18).

Die Fallzahlen werden aus den Dateien gelesen, nicht von Hand eingetragen. Für die neue Messung
(D39) stehen, solange `results/tf2_mixed/panel.json` und `fehler.json` fehlen, die vorab
festgelegten Mengen aus `config` (gestrichelte Kästen); danach die tatsächlichen Zahlen (AP24).
"""

import json

import matplotlib.pyplot as plt
import polars as pl
from matplotlib.patches import FancyBboxPatch

from sov import config
from sov.plotting.style import CM, COLORS, _de_number, apply_style, save_fig

P = config.PROCESSED_DIR
Q = config.CODING_DIR / "questions"
YEARS = range(config.TREND_START, config.YEARS[-1] + 1)
VERFAHREN = {"tfidf": "TF-IDF + log. Regression", "setfit": "SetFit", "deberta": "DeBERTa-v3"}


def de(x: float, d: int = 0) -> str:
    return _de_number(x, d)


# ----------------------------------------------------------------------------- Daten
def counts() -> dict:
    """Alle Zahlen für das Diagramm aus den Ergebnisdateien und der Konfiguration."""
    k = json.loads((config.RESULTS_DIR / "kennzahlen.json").read_text(encoding="utf-8"))
    groups = json.loads((P / "groups.json").read_text(encoding="utf-8"))
    tc = pl.read_csv(P / "text_counts_all.csv").filter(pl.col("messung") == "ap10")
    n_all = int(tc.unique("year")["n_year"].sum())
    gi = pl.read_csv(P / "group_index.csv").filter(
        (pl.col("variante") == "runde2")
        & (pl.col("population") == "klassisch")
        & (pl.col("year") == config.BASE_YEAR)
    )

    def n(zaehlung: str, gruppe: str) -> int:
        row = gi.filter((pl.col("zaehlung") == zaehlung) & (pl.col("gruppe") == gruppe))
        return int(row["n_group"].item())

    both = n("beide", "G") - n("nur_eine", "G")
    with_group = n("nur_eine", "G") + n("nur_eine", "U") + both
    total_base = int(gi["n_total"][0])
    lab = pl.read_csv(Q / "labels_600.csv")
    split = pl.read_csv(Q / "split.csv")
    old_train = int((split["split"] == "train").sum())
    pool = config.TF2_POOL_PER_YEAR * len(YEARS) + old_train
    per_year = config.TF2_HOLDOUT_PER_YEAR
    holdout = sum(config.TF2_HOLDOUT_PER_YEAR_MAIN.get(y, per_year) for y in YEARS)
    return {
        "n_all": n_all,
        "n_tags": len(pl.read_csv(P / "tags_candidates.csv")),
        "tags_g": len(groups["G"]),
        "tags_u": len(groups["U"]),
        "kappa_tags": k["kodierung"]["kappa_tags_runde2"]["kappa"],
        "kappa_tags_pruef": k["kodierung"]["pruefung_kappa_tags"]["kappa"],
        "anteil_mit_gruppe": with_group / total_base,
        "n_sample": int(split.height),
        "kappa_fragen": k["kodierung"]["kappa_fragen"]["kappa"],
        "konsens": lab.height,
        "train": int((lab["split"] == "train").sum()),
        "test": int((lab["split"] == "test").sum()),
        "macro_f1": k["tf2"]["text"]["macro_f1"],
        "pool": pool,
        "holdout": holdout,
        "panel": _read(config.TF2_DIR / "panel.json"),
        "fehler": _read(config.TF2_DIR / "fehler.json"),
    }


def _read(path) -> dict | None:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


# ----------------------------------------------------------------------------- Zeichnen
def _box(ax, x, y, w, h, text, planned=False):
    ax.add_patch(
        FancyBboxPatch(
            (x - w / 2, y - h / 2), w, h,
            boxstyle="round,pad=0,rounding_size=0.012",
            fc="white", ec=COLORS["ink2"] if planned else COLORS["axis"],
            lw=0.9, ls=(0, (3, 2)) if planned else "-",
        )
    )  # fmt: skip
    ax.text(x, y, text, ha="center", va="center", fontsize=7, color=COLORS["gesamt"],
            linespacing=1.3)  # fmt: skip


def _arrow(ax, x0, y0, x1, y1):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                arrowprops={"arrowstyle": "-|>", "color": COLORS["ink2"], "lw": 0.7,
                            "mutation_scale": 7, "shrinkA": 0, "shrinkB": 0})  # fmt: skip


def make() -> list[str]:
    apply_style()
    c = counts()
    fig = plt.figure(figsize=(16 * CM, 13 * CM))
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    left, right = 0.13, 0.995
    colw = (right - left) / 3
    xs = [left + colw * (i + 0.5) for i in range(3)]
    w, h = colw - 0.025, 0.105
    rows = [0.665, 0.515, 0.365, 0.215]

    # Quelle oben, Ergebnis unten (über alle Spalten)
    top_y, bot_y, wide_h = 0.945, 0.055, 0.06
    _box(ax, 0.5 * (left + right), top_y, right - left - 0.025, wide_h,
         f"{de(c['n_all'])} klassische Fragen, Oktober {YEARS[0]}–{YEARS[-1]} "
         "(ohne neue Fragetypen)")  # fmt: skip
    _box(ax, 0.5 * (left + right), bot_y, right - left - 0.025, wide_h,
         "je Jahr: Fragen je Kategorie, Anteil an allen Fragen, "
         f"Veränderung {config.BASE_YEAR} → {config.MAIN_POST_YEAR} in %")  # fmt: skip

    fe, pa = c["fehler"], c["panel"]
    if fe is None:
        roles = ("Gegenprobe", "Gegenprobe", "Hauptmessung, wenn die Kriterien\nerfüllt sind "
                 "(geplant)")  # fmt: skip
    elif fe["hauptmessung"]:
        roles = ("Gegenprobe", "Gegenprobe", "Hauptmessung\n(Kriterien (a) und (b) erfüllt)")
    else:
        roles = ("gleichrangig", "gleichrangig", "keine Hauptmessung\n(Kriterium verfehlt, D39)")
    heads = list(zip(("Weg 1: nur Tags", "Weg 2: nur Text (AP10)", "Weg 3: Text + Tags (D39)"),
                     roles, strict=True))  # fmt: skip
    head_y = 0.81
    for x, (title, role) in zip(xs, heads, strict=True):
        _arrow(ax, x, top_y - wide_h / 2, x, head_y + 0.035)
        ax.text(x, head_y + 0.02, title, ha="center", va="center", fontsize=8,
                fontweight="bold", color=COLORS["gesamt"])  # fmt: skip
        ax.text(x, head_y - 0.025, role, ha="center", va="center", fontsize=7,
                color=COLORS["ink2"], linespacing=1.2)  # fmt: skip
        _arrow(ax, x, head_y - 0.06, x, rows[0] + h / 2)

    pct = c["anteil_mit_gruppe"] * 100
    cells = [
        [
            f"{c['n_tags']} Tags mit ≥ 150 Fragen\nim Oktober {config.BASE_YEAR}",
            "Qwen + Phi-4 ordnen jeden Tag ein\n"
            f"(Name + Wiki-Auszug), κ = {de(c['kappa_tags'], 2)}",
            f"nur gleiche Urteile: {c['tags_g']} G-Tags,\n{c['tags_u']} U-Tags; Prüfung "
            f"κ = {de(c['kappa_tags_pruef'], 2)}",
            f"Frage zählt bei ≥ 1 Gruppen-Tag\n({config.BASE_YEAR}: {de(pct)} % der Fragen)",
        ],
        [
            f"{de(c['n_sample'])} Zufallsfragen (50 je Jahr)\n+ 30 Kalibrierungsfragen",
            f"Qwen + Phi-4 lesen Titel, Text,\nCode (ohne Tags), κ = {de(c['kappa_fragen'], 2)}",
            f"Konsens {c['konsens']} Fragen:\n{c['train']} Training, {c['test']} Test",
            f"SetFit (Macro-F1 {de(c['macro_f1'], 2)})\nordnet alle Fragen ein",
        ],
        [
            f"{de(c['pool'] + c['holdout'])} Zufallsfragen: {de(c['pool'])}\n"
            f"Training, {de(c['holdout'])} Prüfmenge",
            "Qwen, Phi-4, Ministral lesen\nTitel, Text, Code, Tags; Mehrheit"
            + ("" if pa is None else f"\n(Fleiss-κ = {de(pa['panel']['fleiss_kappa'], 2)})"),
            f"Prüfung der Referenz (κ ≥ {de(config.KAPPA_MIN, 2)}):\n"
            + ("durch ein viertes Sprachmodell" if pa is None
               else f"Gemma 4 12B, κ = {de(pa['kriterium_a']['kappa'], 2)}"),
            (f"Klassifikator (Macro-F1 ≥ {de(config.MACRO_F1_MIN, 2)}),\n"
             "alle Fragen, Korrektur je Zeitraum") if fe is None
            else (f"{VERFAHREN[fe['gewinner']]} (Macro-F1 "
                  f"{de(fe['kriterium_b']['macro_f1'], 2)})\nordnet alle Fragen ein;\n"
                  "Korrektur je Zeitraum"),
        ],
    ]  # fmt: skip
    for col, (x, texts) in enumerate(zip(xs, cells, strict=True)):
        for i, (y, t) in enumerate(zip(rows, texts, strict=True)):
            _box(ax, x, y, w, h, t, planned=col == 2 and fe is None)
            if i < len(rows) - 1:
                _arrow(ax, x, y - h / 2, x, rows[i + 1] + h / 2)
        _arrow(ax, x, rows[-1] - h / 2, x, bot_y + wide_h / 2)

    for y, label in zip(rows, ["Auswahl", "Einordnung\ndurch Sprach-\nmodelle", "Referenz",
                               "Zählung"], strict=True):  # fmt: skip
        ax.text(0.005, y, label, ha="left", va="center", fontsize=7, color=COLORS["ink2"],
                linespacing=1.2)  # fmt: skip
    return save_fig(fig, "F28_ablauf_tf2")
