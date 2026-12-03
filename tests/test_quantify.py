"""Tests für sov.quantify (PPI, Forman, Kennzahlen D34) mit Hand-Beispielen."""

import numpy as np
import pytest

from sov.quantify import (
    diff_pp,
    forman_adjust,
    interval,
    pct_change,
    ppi_bootstrap,
    ppi_shares,
    rectifier,
    u_share_gu,
)

L = ["G", "U", "S"]


def test_rectifier_hand():
    # Vorhersage G G U U, Referenz G U U U: G 1/4 − 2/4 = −0,25; U 3/4 − 2/4 = +0,25; S 0
    r = rectifier(["G", "G", "U", "U"], ["G", "U", "U", "U"], L)
    assert r.tolist() == pytest.approx([-0.25, 0.25, 0.0])


def test_ppi_shares_hand():
    counted = np.array([[0.6, 0.3, 0.1], [0.5, 0.4, 0.1]])
    rect = np.array([[-0.25, 0.25, 0.0], [0.1, -0.1, 0.0]])
    out = ppi_shares(counted, [0, 1], rect)
    assert out[0].tolist() == pytest.approx([0.35, 0.55, 0.1])
    assert out[1].tolist() == pytest.approx([0.6, 0.3, 0.1])


def test_ppi_bootstrap_point_and_degenerate():
    counted = np.array([[0.6, 0.3, 0.1]])
    hold = [(["G", "G", "U", "U"], ["G", "U", "U", "U"])]
    point, boots = ppi_bootstrap(counted, [0], hold, L, n_boot=200, seed=1)
    assert point[0].tolist() == pytest.approx([0.35, 0.55, 0.1])
    assert boots.shape == (200, 1, 3)
    # Ohne Abweichung in der Prüfmenge ist jede Ziehung gleich der Zählung
    _, b2 = ppi_bootstrap(counted, [0], [(["G", "U"], ["G", "U"])], L, n_boot=50, seed=1)
    assert np.allclose(b2, counted)


def test_interval():
    lo, hi = interval(np.arange(101, dtype=float))
    assert (lo, hi) == pytest.approx((2.5, 97.5))


def test_pct_change_and_diff_pp_hand():
    # D34-Beispiel: G 56.056 -> 10.282 (−81,66 %), U 7.110 -> 1.996 (−71,93 %), Differenz +9,73
    assert pct_change(56056, 10282) == pytest.approx(-81.657, abs=1e-3)
    assert diff_pp(56056, 10282, 7110, 1996) == pytest.approx(9.731, abs=1e-3)
    assert pct_change(100, 150) == pytest.approx(50.0)


def test_u_share_gu():
    assert u_share_gu(25, 75) == pytest.approx(0.25)


def test_forman_hand():
    # wahr G: 8 G, 2 U; wahr U: 1 G, 9 U; beobachtet 50/50 -> π_G = 4/7, π_U = 3/7
    pi = forman_adjust([0.5, 0.5], [[8, 2], [1, 9]])
    assert pi.tolist() == pytest.approx([4 / 7, 3 / 7])
    assert forman_adjust([0.5, 0.5], [[8, 2], [10, 0]]) is None
