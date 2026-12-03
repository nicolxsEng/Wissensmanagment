"""AP22 (D39 Regel 9): Zählen und korrigieren je Zeitraum.

Hauptkorrektur: Prediction-Powered Inference (Angelopoulos et al. 2023) für Anteile:
    korrigierter Anteil = gezählter Anteil (alle Fragen des Jahres)
                          + Anteil laut Panel − Anteil laut Klassifikator (Prüffragen des Zeitraums)
Intervalle per Bootstrap über die Prüffragen (die Zählung über alle Fragen hat keinen
Stichprobenfehler). Gegenprobe: Forman (2008), adjusted classify and count, je Zeitraum.

Reine Funktionen; Tests in tests/test_quantify.py.
"""

from collections.abc import Sequence

import numpy as np


def rectifier(pred: Sequence[str], true: Sequence[str], labels: Sequence[str]) -> np.ndarray:
    """Je Kategorie: Anteil laut Referenz − Anteil laut Klassifikator (gleiche Prüffragen)."""
    p, t = np.asarray(pred), np.asarray(true)
    return np.array([(t == lab).mean() - (p == lab).mean() for lab in labels])


def ppi_shares(counted: np.ndarray, period_of_year: Sequence[int], rect: np.ndarray) -> np.ndarray:
    """counted: Jahre × Kategorien (gezählte Anteile); rect: Zeiträume × Kategorien."""
    return np.asarray(counted, dtype=float) + np.asarray(rect)[list(period_of_year)]


def ppi_bootstrap(
    counted: np.ndarray,
    period_of_year: Sequence[int],
    holdout: Sequence[tuple[Sequence[str], Sequence[str]]],
    labels: Sequence[str],
    n_boot: int,
    seed: int,
) -> tuple[np.ndarray, np.ndarray]:
    """Punktschätzung (Jahre × Kategorien) und Bootstrap-Ziehungen (B × Jahre × Kategorien).

    holdout[z] = (Vorhersagen, Referenz) der Prüffragen von Zeitraum z; je Wiederholung werden
    die Prüffragen jedes Zeitraums unabhängig mit Zurücklegen gezogen.
    """
    point = ppi_shares(counted, period_of_year, np.array([rectifier(p, t, labels)
                                                          for p, t in holdout]))  # fmt: skip
    rng = np.random.default_rng(seed)
    arrs = [(np.asarray(p), np.asarray(t)) for p, t in holdout]
    boots = np.empty((n_boot, *point.shape))
    for b in range(n_boot):
        rect = []
        for p, t in arrs:
            i = rng.integers(0, len(p), len(p))
            rect.append(rectifier(p[i], t[i], labels))
        boots[b] = ppi_shares(counted, period_of_year, np.array(rect))
    return point, boots


def interval(draws: np.ndarray, level: float = 0.95) -> tuple[float, float]:
    a = (1 - level) / 2
    return float(np.quantile(draws, a)), float(np.quantile(draws, 1 - a))


def pct_change(n_from: float, n_to: float) -> float:
    """Veränderung in % (D34)."""
    return (n_to / n_from - 1) * 100


def diff_pp(n_g_from: float, n_g_to: float, n_u_from: float, n_u_to: float) -> float:
    """Effektmaß D34: Veränderung U in % − Veränderung G in % (Prozentpunkte)."""
    return pct_change(n_u_from, n_u_to) - pct_change(n_g_from, n_g_to)


def u_share_gu(n_u: float, n_g: float) -> float:
    """Anteil Umgebung an Grundlagen + Umgebung (0–1)."""
    return n_u / (n_u + n_g)


def forman_adjust(observed: Sequence[float], conf: Sequence[Sequence[int]]) -> np.ndarray | None:
    """Forman (2008): löse P(Vorhersage | wahr) · π = beobachtete Anteile.

    conf[i][j] = Zahl der Prüffragen mit wahrer Kategorie i und Vorhersage j. None, wenn eine
    Kategorie keine richtige Vorhersage hat (Matrix singulär, Lösung beliebig).
    """
    c = np.asarray(conf, dtype=float)
    if any(c[i, i] == 0 for i in range(len(c))):
        return None
    m = (c / c.sum(axis=1, keepdims=True)).T  # Spalte i = P(Vorhersage | wahr = i)
    pi, *_ = np.linalg.lstsq(m, np.asarray(observed, dtype=float), rcond=None)
    pi = np.clip(pi, 0, 1)
    return pi / pi.sum()
