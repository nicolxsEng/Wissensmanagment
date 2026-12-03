"""Tests für sov.tf2 (D39/D40) mit von Hand gerechneten Beispielen.

Beispiel-Panel (3 Stimmen, Kategorien G, U, S):
  Einheit 1: G G G  -> [3, 0, 0]
  Einheit 2: G G U  -> [2, 1, 0]
  Einheit 3: U U U  -> [0, 3, 0]
  Einheit 4: G U S  -> [1, 1, 1]
Fleiss: P_i = 1, 1/3, 1, 0 -> P̄ = 7/12; p_j = 6/12, 5/12, 1/12 -> Pe = 62/144 = 31/72;
        κ = (7/12 - 31/72) / (1 - 31/72) = 11/41.
AC1:    Pe = (36 + 35 + 11) / 144 / 2 = 41/144; AC1 = (84 - 41) / (144 - 41) = 43/103.
α:      Koinzidenzen GG 4, GU 1,5, GS 0,5, UU 3, US 0,5 (symmetrisch); n_c = 6, 5, 1; n = 12;
        Σ_{c≠k} o = 5; Σ_{c≠k} n_c n_k = 144 - 62 = 82; α = 1 - 11 · 5 / 82 = 27/82.
"""

import numpy as np
import polars as pl
import pytest

from sov.tf2 import (
    anonymous_codes,
    draw_tf2_sample,
    fleiss_kappa,
    gwet_ac1,
    krippendorff_alpha,
    majority,
    soft_labels,
    vote_counts,
)

ROWS = [("G", "G", "G"), ("G", "G", "U"), ("U", "U", "U"), ("G", "U", "S")]


def test_vote_counts():
    m = vote_counts(ROWS)
    assert m.tolist() == [[3, 0, 0], [2, 1, 0], [0, 3, 0], [1, 1, 1]]
    assert vote_counts([("G", None, "S")]).tolist() == [[1, 0, 1]]


def test_fleiss_kappa_hand():
    assert fleiss_kappa(vote_counts(ROWS)) == pytest.approx(11 / 41)


def test_fleiss_ignores_incomplete_units():
    rows = [*ROWS, ("G", None, "G")]
    assert fleiss_kappa(vote_counts(rows)) == pytest.approx(11 / 41)


def test_gwet_ac1_hand():
    assert gwet_ac1(vote_counts(ROWS)) == pytest.approx(43 / 103)


def test_krippendorff_alpha_hand():
    assert krippendorff_alpha(vote_counts(ROWS)) == pytest.approx(27 / 82)


def test_perfect_agreement():
    rows = [("G", "G", "G"), ("U", "U", "U"), ("S", "S", "S")]
    m = vote_counts(rows)
    assert fleiss_kappa(m) == pytest.approx(1.0)
    assert krippendorff_alpha(m) == pytest.approx(1.0)
    assert gwet_ac1(m) == pytest.approx(1.0)


def test_majority():
    assert majority(("G", "G", "G")) == ("G", "3:0")
    assert majority(("G", "U", "G")) == ("G", "2:1")
    assert majority(("G", "U", "S")) == (None, "keine")
    assert majority(("G", None, "G")) == ("G", "2:1")
    assert majority((None, None, "U")) == (None, "keine")
    assert majority((None, None, None)) == (None, "keine")


def test_soft_labels():
    s = soft_labels(np.array([[2.0, 1.0, 0.0], [0.0, 0.0, 0.0]]))
    assert s[0].tolist() == pytest.approx([2 / 3, 1 / 3, 0])
    assert s[1].tolist() == [0, 0, 0]


def _questions() -> pl.DataFrame:
    ids = list(range(1, 61))
    return pl.DataFrame({
        "question_id": ids,
        "year": [2020] * 30 + [2021] * 30,
        "is_classic": [i % 10 != 0 for i in ids],  # 10, 20, … sind keine klassischen Fragen
    })  # fmt: skip


def test_draw_tf2_sample_sizes_and_exclusion():
    q = _questions()
    excl = {1, 2, 31}
    s = draw_tf2_sample(q, excl, [2020, 2021], pool_per_year=5, holdout_per_year=3,
                        holdout_main={2021: 4}, seed=7)  # fmt: skip
    assert s.filter(pl.col("year") == 2020)["teil"].value_counts().sort("teil").rows() == [
        ("pool", 5), ("pruef", 3)]  # fmt: skip
    assert s.filter(pl.col("year") == 2021)["teil"].value_counts().sort("teil").rows() == [
        ("pool", 5), ("pruef", 4)]  # fmt: skip
    assert not set(s["question_id"]) & excl
    assert all(i % 10 != 0 for i in s["question_id"])
    assert s["question_id"].n_unique() == s.height


def test_draw_tf2_sample_reproducible_and_small_years():
    q = _questions()
    a = draw_tf2_sample(q, set(), [2020, 2021], pool_per_year=5, holdout_per_year=3, seed=7)
    b = draw_tf2_sample(q, set(), [2020, 2021], pool_per_year=5, holdout_per_year=3, seed=7)
    assert a.equals(b)
    # zu wenige Fragen: Prüfmenge zuerst
    small = draw_tf2_sample(q, set(), [2020], pool_per_year=40, holdout_per_year=3, seed=7)
    assert small.height == 27
    assert (small["teil"] == "pruef").sum() == 3


def test_anonymous_codes():
    c = anonymous_codes(12, seed=1)
    assert sorted(c) == [f"M{str(i).zfill(4)}" for i in range(1, 13)]
    assert c == anonymous_codes(12, seed=1)
    assert c != sorted(c)


def test_wilson_hand():
    # k = 5, n = 10, z = 1,96: Mitte (0,5 + 0,19208) / 1,38416 = 0,5;
    # Halbbreite 1,96 · √(0,025 + 0,0096040) / 1,38416 = 1,96 · 0,186022 / 1,38416 = 0,263413
    from sov.tf2 import wilson

    p, lo, hi = wilson(5, 10)
    assert p == pytest.approx(0.5)
    assert lo == pytest.approx(0.5 - 0.263413, abs=1e-5)
    assert hi == pytest.approx(0.5 + 0.263413, abs=1e-5)


def test_choose_rule():
    from sov.tf2 import choose

    order = ("tfidf", "setfit", "deberta")
    assert choose({"tfidf": 0.70, "setfit": 0.75, "deberta": 0.78}, order) == "deberta"
    assert choose({"tfidf": 0.70, "setfit": 0.775, "deberta": 0.78}, order) == "setfit"  # 0,005
    assert choose({"tfidf": 0.78, "setfit": 0.70, "deberta": 0.785}, order) == "tfidf"
    assert choose({"tfidf": 0.70, "setfit": 0.77, "deberta": 0.78}, order) == "deberta"  # 0,01
