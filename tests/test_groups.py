import numpy as np
import polars as pl
import pytest

from sov import config
from sov.groups import (
    TagMatrix,
    distance,
    group_shares,
    index_distance,
    leave_one_out,
    permutation_summary,
    random_group_shares,
    tag_shift,
)


@pytest.fixture
def q():
    # 2022: 10 Fragen, 4 mit g-Tag, 2 mit u-Tag (eine davon mit beiden)
    # 2024: 10 Fragen, 1 mit g-Tag, 3 mit u-Tag
    rows = (
        [(2022, ["a"]), (2022, ["a", "b"]), (2022, ["b"]), (2022, ["a", "x"]), (2022, ["x", "a"])]
        + [(2022, ["x"])] * 4
        + [(2022, ["x", "y"])]
        + [(2024, ["b"]), (2024, ["x"]), (2024, ["x"]), (2024, ["x"])]
        + [(2024, ["z"])] * 6
    )
    return pl.DataFrame({"year": [r[0] for r in rows], "tags": [r[1] for r in rows]})


def test_group_shares_and_index(q):
    s = group_shares(q, {"G": ["a", "b"], "U": ["x"]})
    g = {r["year"]: r for r in s.filter(pl.col("gruppe") == "G").to_dicts()}
    assert g[2022]["n_group"] == 5 and g[2022]["n_total"] == 10  # Frage mit a und b zählt einmal
    assert g[2024]["share"] == pytest.approx(0.1)
    assert g[2024]["index"] == pytest.approx(0.1 / 0.5 * 100)
    u = {r["year"]: r for r in s.filter(pl.col("gruppe") == "U").to_dicts()}
    assert u[2022]["n_group"] == 7 and u[2024]["n_group"] == 3
    assert distance(s, 2024) == pytest.approx(u[2024]["index"] - g[2024]["index"])


def test_exclusive_drops_overlap(q):
    s = group_shares(q, {"G": ["a", "b"], "U": ["x"]}, exclusive=True)
    g22 = s.filter((pl.col("gruppe") == "G") & (pl.col("year") == 2022))["n_group"].item()
    assert g22 == 3  # zwei Fragen mit a und x fallen weg


def test_tagmatrix_matches_polars(q):
    tags = ["a", "b", "x", "y", "z"]
    tm = TagMatrix(q, tags, [2022, 2024])
    sh = tm.shares(tm.indicator([["a", "b"], ["x"]]))
    ref = group_shares(q, {"G": ["a", "b"], "U": ["x"]})
    for j, gname in enumerate(("G", "U")):
        for i, y in enumerate((2022, 2024)):
            exp = ref.filter((pl.col("gruppe") == gname) & (pl.col("year") == y))["share"].item()
            assert sh[i, j] == pytest.approx(exp)


def test_random_groups_disjoint_and_reproducible(q):
    tm = TagMatrix(q, ["a", "b", "x", "y", "z"], [2022, 2024])
    g1, u1 = random_group_shares(tm, 2, 1, n_perm=50, seed=1)
    g2, u2 = random_group_shares(tm, 2, 1, n_perm=50, seed=1)
    assert np.array_equal(g1, g2) and np.array_equal(u1, u2)
    assert g1.shape == (2, 50)


def test_permutation_summary():
    r = permutation_summary(5.0, np.array([1.0, 2.0, 6.0, np.nan]))
    assert r["n_perm"] == 3 and r["k_ge"] == 1 and r["p"] == pytest.approx(0.5)


def test_leave_one_out_and_index_distance(q):
    tm = TagMatrix(q, ["a", "b", "x", "y", "z"], [2022, 2024])
    loo = leave_one_out(tm, ["a", "b"], ["x", "y"], 2024, 2022)
    assert loo.height == 4
    sh = tm.shares(tm.indicator([["a"], ["x", "y"]]))
    d = index_distance(tm, sh[:, [0]], sh[:, [1]], 2024, 2022)[0]
    ref = group_shares(q, {"G": ["a"], "U": ["x", "y"]})
    exp = distance(ref, 2024)
    assert d == pytest.approx(exp)
    assert loo.filter(pl.col("ohne_tag") == "b")["abstand"].item() == pytest.approx(exp)


def test_tag_shift(q):
    q2 = pl.concat([q, pl.DataFrame({"year": [2019] * 4, "tags": [["a"], ["x"], ["x"], ["z"]]})])
    t = tag_shift(q2, ["a", "x"]).to_dicts()
    a = next(r for r in t if r["tag"] == "a")
    assert a["n_2022"] == 4 and a["n_2024"] == 0 and a["behalten"] == 0
    assert a["vortrend"] == pytest.approx((4 / 10) / (1 / 4))


@pytest.mark.skipif(not config.QUESTIONS_PARQUET.exists(), reason="Daten fehlen")
def test_reproduces_projektstand():
    """Projektstand 8.3: 20+20 Tags, alle Fragen, rohe Tags -> Index 2024 52,5 und 129,1."""
    from sov.io import load_questions

    g = [
        "list",
        "dictionary",
        "pandas",
        "for-loop",
        "arrays",
        "oop",
        "string",
        "function",
        "csv",
        "if-statement",
        "dataframe",
        "loops",
        "regex",
        "recursion",
        "class",
        "json",
        "sql",
        "sorting",
        "numpy",
        "algorithm",
    ]  # noqa: SIM905
    u = [
        "git",
        "github",
        "github-actions",
        "docker",
        "docker-compose",
        "kubernetes",
        "windows",
        "linux",
        "macos",
        "ubuntu",
        "vs-code",
        "visual-studio",
        "xcode",
        "android-studio",
        "azure",
        "amazon-web-services",
        "google-cloud-platform",
        "npm",
        "pip",
        "nginx",
    ]  # noqa: SIM905
    q = load_questions(["year", "tags"], canonical_tags=False)
    s = group_shares(q, {"G": g, "U": u})
    idx = {(r["gruppe"], r["year"]): r["index"] for r in s.to_dicts()}
    assert round(idx[("G", 2024)], 1) == 52.5
    assert round(idx[("U", 2024)], 1) == 129.1


def test_group_question_metrics():
    from sov.groups import group_question_metrics

    q = pl.DataFrame(
        {
            "year": [2022, 2022, 2022, 2022, 2024],
            "tags": [["a"], ["a", "b"], ["b"], ["x"], ["b"]],
            "body_len_nocode": [100, 300, 500, 999, 50],
            "is_closed": [False, True, True, True, False],
        }
    )
    m = group_question_metrics(q, {"G": ["a"], "U": ["b"]})
    g22 = m.filter((pl.col("gruppe") == "G") & (pl.col("year") == 2022)).row(0, named=True)
    assert g22["n"] == 2 and g22["body_len_median"] == 200  # Median von 100 und 300
    assert g22["closed_share"] == 0.5
    u22 = m.filter((pl.col("gruppe") == "U") & (pl.col("year") == 2022)).row(0, named=True)
    assert u22["n"] == 2 and u22["body_len_median"] == 400 and u22["closed_share"] == 1.0
    assert u22["body_len_q25"] == 350  # lineare Interpolation wie in metrics.py
    assert m.filter(pl.col("year") == 2024).height == 1  # G 2024 ohne Fragen: keine Zeile


def test_gap_pp_equals_difference_of_percent_changes():
    """Index-Abstand × N_y/N_b = Differenz der prozentualen Veränderung der Anzahlen (Pp.)."""
    from sov.groups import gap_pp

    n_b, n_y = 1000, 250  # alle Fragen Basisjahr / Vergleichsjahr
    g_b, g_y, u_b, u_y = 500, 100, 60, 20  # Fragen je Gruppe
    idx_g = (g_y / n_y) / (g_b / n_b) * 100  # 80
    idx_u = (u_y / n_y) / (u_b / n_b) * 100  # 133,3
    direct = ((u_y / u_b - 1) - (g_y / g_b - 1)) * 100  # −66,7 − (−80) = +13,3
    assert abs(gap_pp(idx_u - idx_g, n_y, n_b) - direct) < 1e-9


def test_share_within_pair():
    """Anteil U an G + U: 25 U und 75 G -> 25 %; Rest der Fragen spielt keine Rolle."""
    from sov.groups import share_within_pair

    assert share_within_pair(25, 75) == pytest.approx(25.0)
    assert share_within_pair(10_716, 12_169) == pytest.approx(10_716 / 22_885 * 100)  # AP10 2024
    assert share_within_pair(0, 10) == 0.0
