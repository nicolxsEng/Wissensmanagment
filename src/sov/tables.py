"""Tabellen fürs Paper (AP13): deutsches Zahlenformat und Ausgabe als CSV, Markdown und LaTeX.

LaTeX-Präambel: \\usepackage{booktabs,amssymb,array,adjustbox} (zu breite Tabellen werden
auf Textbreite verkleinert, schmale bleiben unverändert).

CSV enthält die ungerundeten Werte (maschinenlesbar), Markdown und LaTeX die formatierte Fassung.
"""

import math

import polars as pl

from sov import config

LATEX_MAP = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#",
             "_": r"\_", "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}",
             "^": r"\textasciicircum{}", "→": r"$\rightarrow$", "≥": r"$\geq$", "≤": r"$\leq$",
             "−": r"$-$", "κ": r"$\kappa$", "≈": r"$\approx$", "Δ": r"$\Delta$",
             "β": r"$\beta$", "▼": r"$\blacktriangledown$", "▲": r"$\blacktriangle$",
             "…": r"\dots{}", "↔": r"$\leftrightarrow$"}  # fmt: skip


def fmt_num(x: float | None, d: int = 1, sign: bool = False) -> str:
    """Deutsches Zahlenformat (Tausenderpunkt, Dezimalkomma, echtes Minus); fehlend → „–“."""
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "–"
    s = f"{abs(x):,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    if x < 0 and float(s.replace(".", "").replace(",", ".")) != 0:
        return "−" + s
    return ("+" + s) if sign and x > 0 else s


def fmt_pct(x: float | None, d: int = 1, sign: bool = False) -> str:
    """Anteil (0–1) als Prozent."""
    return "–" if x is None else fmt_num(100 * x, d, sign) + " %"


def latex_escape(s: str) -> str:
    return "".join(LATEX_MAP.get(c, c) for c in s)


def to_markdown(df: pl.DataFrame) -> str:
    cols = df.columns
    lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    lines += ["| " + " | ".join(str(v) for v in row) + " |" for row in df.iter_rows()]
    return "\n".join(lines)


def _is_numeric(col: pl.Series) -> bool:
    vals = [str(v) for v in col.to_list() if str(v) not in ("–", "")]
    return bool(vals) and all(
        v.lstrip("+−-").replace(".", "").replace(",", "").replace(" %", "").isdigit() for v in vals
    )


def to_latex(
    df: pl.DataFrame, caption: str, label: str, notes: str = "", align: str | None = None
) -> str:
    """booktabs-Tabelle; Spalten mit Zahlen rechtsbündig, sonst `align` (z. B. „lp{10cm}“)."""
    if align is None:
        align = "".join("r" if i and _is_numeric(df[c]) else "l" for i, c in enumerate(df.columns))
    body = [" & ".join(latex_escape(str(v)) for v in row) + r" \\" for row in df.iter_rows()]
    out = [
        r"\begin{table}[htbp]",
        r"\centering",
        r"\small",
        rf"\caption{{{latex_escape(caption)}}}",
        rf"\label{{{label}}}",
        r"\begin{adjustbox}{max width=\textwidth}",
        rf"\begin{{tabular}}{{{align}}}",
        r"\toprule",
        " & ".join(latex_escape(c) for c in df.columns) + r" \\",
        r"\midrule",
        *body,
        r"\bottomrule",
        r"\end{tabular}",
        r"\end{adjustbox}",
    ]
    if notes:
        out.append(rf"\par\smallskip\footnotesize {latex_escape(notes)}")
    out.append(r"\end{table}")
    return "\n".join(x for x in out if x) + "\n"


def write_table(tid: str, name: str, raw: pl.DataFrame, shown: pl.DataFrame, caption: str,
                notes: str = "", align: str | None = None) -> str:  # fmt: skip
    """Schreibt tables/<tid>_<name>.csv (roh), .md und .tex (formatiert); gibt Markdown zurück."""
    config.TABLES_DIR.mkdir(parents=True, exist_ok=True)
    stem = config.TABLES_DIR / f"{tid}_{name}"
    raw.write_csv(stem.with_suffix(".csv"))
    md = f"**{tid}** {caption}\n\n{to_markdown(shown)}\n" + (f"\n*{notes}*\n" if notes else "")
    stem.with_suffix(".md").write_text(md, encoding="utf-8")
    stem.with_suffix(".tex").write_text(
        to_latex(shown, caption, f"tab:{tid.lower()}", notes, align), encoding="utf-8"
    )
    return md
