"""Tests für die Kennzahlen-Sammlung (AP13)."""

import math

from sov.report import get, pct_change, put


def test_put_get_nested():
    d: dict = {}
    put(d, "tf2.abstand_2024", 44.42473593)
    put(d, "tf2.gruppen.n_u", 14)
    put(d, "tf1.leer", math.nan)
    assert d == {"tf2": {"abstand_2024": 44.4247, "gruppen": {"n_u": 14}}, "tf1": {"leer": None}}
    assert get(d, "tf2.gruppen.n_u") == 14


def test_pct_change():
    assert round(pct_change(52333, 105739), 1) == -50.5
    assert pct_change(150, 100) == 50
