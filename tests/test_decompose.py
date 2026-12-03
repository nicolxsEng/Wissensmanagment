"""Tests für sov.decompose (Kitagawa) mit von Hand gerechneten Beispielen.

Jahr 1: q1 [a] U, q2 [a] G, q3 [a, b] U (je 1/2), q4 [x] G (kein Kandidat)
  a: Gewicht 2,5/4 = 0,625, U-Anteil 1,5/2,5 = 0,6; b: 0,125, 1,0; ohne: 0,25, 0,0; P1 = 0,5
Jahr 2: q5 [b] U, q6 [b] U, q7 [a] G, q8 [c] U (kein Kandidat)
  a: 0,25, 0,0; b: 0,5, 1,0; ohne: 0,25, 1,0; P2 = 0,75
zwischen = (0,25−0,625)·0,3 + (0,5−0,125)·1 + 0 = −0,1125 + 0,375 = 0,2625
innerhalb = (0−0,6)·0,4375 + 0 + (1−0)·0,25 = −0,2625 + 0,25 = −0,0125; Summe 0,25
"""

import numpy as np
import polars as pl
import pytest

from sov.decompose import NO_TAG, decompose_years, kitagawa, quantile_groups, tag_group_table


def _df() -> pl.DataFrame:
    return pl.DataFrame({
        "year": [1, 1, 1, 1, 2, 2, 2, 2],
        "tags": [["a"], ["a"], ["a", "b"], ["x"], ["b"], ["b"], ["a"], ["c"]],
        "is_u": [True, False, True, False, True, True, False, True],
    })  # fmt: skip


def test_tag_group_table_hand():
    t = tag_group_table(_df(), {"a", "b"})
    rows = t.filter(pl.col("year") == 1).to_dicts()
    y1 = {r["gruppe"]: (r["gewicht"], r["anteil"]) for r in rows}
    assert y1["a"] == pytest.approx((0.625, 0.6))
    assert y1["b"] == pytest.approx((0.125, 1.0))
    assert y1[NO_TAG] == pytest.approx((0.25, 0.0))


def test_decompose_years_hand():
    r = decompose_years(tag_group_table(_df(), {"a", "b"}), 1, 2)
    assert r["gesamt"] == pytest.approx(0.25)
    assert r["zwischen"] == pytest.approx(0.2625)
    assert r["innerhalb"] == pytest.approx(-0.0125)
    assert r["zwischen"] + r["innerhalb"] == pytest.approx(r["gesamt"])


def test_kitagawa_missing_group():
    # Gruppe 2 fehlt in Jahr 1 -> p1 := p2; zwischen = −0,15 + 0,4; innerhalb = 0,15
    r = kitagawa(np.array([1.0, 0.0]), np.array([0.2, np.nan]),
                 np.array([0.5, 0.5]), np.array([0.4, 0.8]))  # fmt: skip
    assert r["gesamt"] == pytest.approx(0.4)
    assert r["zwischen"] == pytest.approx(0.25)
    assert r["innerhalb"] == pytest.approx(0.15)


def test_quantile_groups():
    assert quantile_groups([5, 10, 15, 40, 45], [10, 20, 30, 40]) == ["Q1", "Q2", "Q2", "Q5", "Q5"]
