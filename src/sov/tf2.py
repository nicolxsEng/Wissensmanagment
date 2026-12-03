"""TF2 neu (D39, D40): Stichprobe, Panel-Mehrheit und Übereinstimmung mehrerer Modelle.

Reine Funktionen; Tests mit Hand-Beispielen in tests/test_tf2.py.

- `draw_tf2_sample`: Trainingspool und gesperrte Prüfmenge je Jahr (D39 Regel 4)
- `majority`: Mehrheit dreier Stimmen mit Spalte `sicherheit` (D39 Regel 3)
- `vote_counts`, `fleiss_kappa`, `krippendorff_alpha`, `gwet_ac1`: Übereinstimmung im Panel
"""

from collections import Counter
from collections.abc import Sequence

import numpy as np
import polars as pl

from sov import config

CATS = list(config.QUESTION_CATEGORIES)


# ----------------------------------------------------------------------------- Stichprobe
def draw_tf2_sample(
    q: pl.DataFrame,
    exclude_ids: set[int],
    years: Sequence[int],
    pool_per_year: int = config.TF2_POOL_PER_YEAR,
    holdout_per_year: int = config.TF2_HOLDOUT_PER_YEAR,
    holdout_main: dict[int, int] | None = None,
    seed: int = config.SEED + config.TF2_SEED_OFFSET,
) -> pl.DataFrame:
    """q: question_id, year, is_classic. Rückgabe: question_id, year, teil ("pool" | "pruef").

    Je Jahr eine Ziehung ohne Zurücklegen (Seed `seed + Jahr`) aus den klassischen Fragen ohne
    `exclude_ids`; die ersten Fragen der Ziehung bilden die Prüfmenge, die übrigen den Pool.
    Gibt es weniger Fragen als verlangt, wird die Prüfmenge zuerst gefüllt.
    """
    holdout_main = config.TF2_HOLDOUT_PER_YEAR_MAIN if holdout_main is None else holdout_main
    excl = list(exclude_ids)
    parts = []
    for y in years:
        sub = (
            q.filter(pl.col("is_classic") & (pl.col("year") == y))
            .filter(~pl.col("question_id").is_in(excl))
            .select("question_id", "year")
            .sort("question_id")
        )
        n_hold = holdout_main.get(y, holdout_per_year)
        n = min(n_hold + pool_per_year, sub.height)
        drawn = sub.sample(n, seed=seed + y, shuffle=True)
        teil = ["pruef" if i < n_hold else "pool" for i in range(n)]
        parts.append(drawn.with_columns(teil=pl.Series(teil, dtype=pl.String)))
    return pl.concat(parts)


def anonymous_codes(n: int, prefix: str = "M", seed: int = config.SEED) -> list[str]:
    """n Codes M0001 … in zufälliger Reihenfolge (verraten weder Jahr noch Teil)."""
    width = max(4, len(str(n)))
    codes = [f"{prefix}{str(i).zfill(width)}" for i in range(1, n + 1)]
    rng = np.random.default_rng(seed)
    return [codes[i] for i in rng.permutation(n)]


# ----------------------------------------------------------------------------- Mehrheit
def majority(votes: Sequence[str | None]) -> tuple[str | None, str]:
    """Mehrheit dreier Stimmen -> (label, sicherheit).

    `3:0` = einstimmig; `2:1` = Grenzfall (zwei gleiche Stimmen; auch wenn die dritte ungültig
    ist); `keine` = keine zwei gleichen gültigen Stimmen (ohne Label).
    """
    valid = [v for v in votes if v is not None]
    if not valid:
        return None, "keine"
    label, n = Counter(valid).most_common(1)[0]
    if n >= 3:
        return label, "3:0"
    if n == 2:
        return label, "2:1"
    return None, "keine"


def vote_counts(rows: Sequence[Sequence[str | None]], cats: Sequence[str] = CATS) -> np.ndarray:
    """Zeilen = Einheiten, Spalten = Kategorien, Wert = Zahl der Stimmen (ungültige fehlen)."""
    idx = {c: i for i, c in enumerate(cats)}
    m = np.zeros((len(rows), len(cats)), dtype=float)
    for r, votes in enumerate(rows):
        for v in votes:
            if v is not None:
                m[r, idx[v]] += 1
    return m


def soft_labels(counts: np.ndarray) -> np.ndarray:
    """Stimmenanteile je Einheit (weiche Labels, D39 Regel 6)."""
    s = counts.sum(axis=1, keepdims=True)
    return np.divide(counts, s, out=np.zeros_like(counts), where=s > 0)


# ----------------------------------------------------------------------------- Übereinstimmung
def _complete(counts: np.ndarray) -> np.ndarray:
    """Nur Einheiten mit derselben (maximalen) Zahl an Stimmen (Fleiss und AC1 brauchen das)."""
    n = counts.sum(axis=1)
    return counts[n == n.max()]


def fleiss_kappa(counts: np.ndarray) -> float:
    """Fleiss (1971): κ = (P̄ − P̄e) / (1 − P̄e); gleiche Zahl an Stimmen je Einheit."""
    c = _complete(np.asarray(counts, dtype=float))
    n = c.sum(axis=1)[0]
    p_i = ((c * (c - 1)).sum(axis=1)) / (n * (n - 1))
    p_bar = p_i.mean()
    p_j = c.sum(axis=0) / c.sum()
    p_e = float((p_j**2).sum())
    return float((p_bar - p_e) / (1 - p_e))


def gwet_ac1(counts: np.ndarray) -> float:
    """Gwet (2008): AC1 = (P̄ − Pe) / (1 − Pe), Pe = Σ π_k (1 − π_k) / (K − 1)."""
    c = _complete(np.asarray(counts, dtype=float))
    n = c.sum(axis=1)[0]
    k = c.shape[1]
    p_bar = (((c * (c - 1)).sum(axis=1)) / (n * (n - 1))).mean()
    pi = c.sum(axis=0) / c.sum()
    p_e = float((pi * (1 - pi)).sum() / (k - 1))
    return float((p_bar - p_e) / (1 - p_e))


def krippendorff_alpha(counts: np.ndarray) -> float:
    """Krippendorffs α, nominal, aus der Koinzidenzmatrix; Einheiten mit < 2 Stimmen fallen weg.

    α = 1 − (n − 1) · Σ_{c≠k} o_ck / Σ_{c≠k} n_c n_k  (Krippendorff 2011, nominal).
    """
    c = np.asarray(counts, dtype=float)
    m = c.sum(axis=1)
    c = c[m >= 2]
    m = m[m >= 2]
    k = c.shape[1]
    o = np.zeros((k, k))
    for row, mu in zip(c, m, strict=True):
        o += (np.outer(row, row) - np.diag(row)) / (mu - 1)
    n_c = o.sum(axis=1)
    n = n_c.sum()
    d_o = o.sum() - np.trace(o)
    d_e = (np.outer(n_c, n_c).sum() - (n_c**2).sum()) / (n - 1)
    return float(1 - d_o / d_e)


# ----------------------------------------------------------------------------- Intervalle
def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float, float]:
    """Anteil k/n mit 95-%-Wilson-Intervall -> (anteil, unten, oben)."""
    if n == 0:
        return float("nan"), float("nan"), float("nan")
    p = k / n
    ctr = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return float(p), float(ctr - h), float(ctr + h)


# ----------------------------------------------------------------------------- Auswahl
def choose(scores: dict[str, float], order: Sequence[str], tie: float = 0.01) -> str:
    """D39 Regel 6: höchster Macro-F1; liegt ein einfacheres Verfahren (früher in `order`)
    weniger als `tie` dahinter, wird dieses gewählt."""
    best = max(scores.values())
    return next(n for n in order if n in scores and best - scores[n] < tie)
