"""Tests für die Tabellenausgabe (AP13): Zahlenformat, LaTeX-Escaping, Markdown."""

import polars as pl

from sov.tables import fmt_num, fmt_pct, latex_escape, to_latex, to_markdown


def test_fmt_num_german():
    assert fmt_num(105739, 0) == "105.739"
    assert fmt_num(-50.507, 1) == "−50,5"
    assert fmt_num(0.004, 2) == "0,00"
    assert fmt_num(12.3, 1, sign=True) == "+12,3"
    assert fmt_num(None) == "–"
    assert fmt_num(float("nan")) == "–"


def test_fmt_pct():
    assert fmt_pct(0.2747) == "27,5 %"
    assert fmt_pct(0.5, 0) == "50 %"


def test_latex_escape():
    assert latex_escape("c# & 50 % a_b") == r"c\# \& 50 \% a\_b"
    assert latex_escape("x → y") == r"x $\rightarrow$ y"


def test_markdown_and_latex():
    df = pl.DataFrame({"Jahr": ["2022"], "Fragen": ["105.739"]})
    md = to_markdown(df)
    assert md.splitlines()[0] == "| Jahr | Fragen |"
    assert md.splitlines()[2] == "| 2022 | 105.739 |"
    tex = to_latex(df, "Fragen je Oktober", "tab:t1")
    assert r"\begin{tabular}{lr}" in tex and r"\toprule" in tex and "2022 & 105.739" in tex
    assert r"\caption{Fragen je Oktober}" in tex and r"\label{tab:t1}" in tex
