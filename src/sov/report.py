"""Kennzahlen fürs Paper (AP13): verschachteltes Wörterbuch mit Punkt-Schlüsseln.

Im Paper wird jede Zahl über ihren Schlüssel aus results/kennzahlen.json übernommen
(z. B. `tf2.abstand_2024`), nie von Hand abgeschrieben.
"""

import math


def put(d: dict, key: str, value, digits: int = 4) -> None:
    """Setzt d["a"]["b"] für key "a.b"; Gleitkommazahlen gerundet, NaN als None."""
    *path, last = key.split(".")
    for p in path:
        d = d.setdefault(p, {})
    if isinstance(value, float):
        value = None if math.isnan(value) else round(value, digits)
    d[last] = value


def get(d: dict, key: str):
    for p in key.split("."):
        d = d[p]
    return d


def pct_change(new: float, old: float) -> float:
    """Veränderung in Prozent (new / old − 1) × 100."""
    return (new / old - 1) * 100
