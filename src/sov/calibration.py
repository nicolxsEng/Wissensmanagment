"""AP20 (D39 Regel 6): Kalibrierung mit Temperaturskalierung und Schwelle „unsicher“.

Reine Funktionen auf numpy-Arrays; Tests in tests/test_calibration.py.

- `fit_temperature`: eine Temperatur T, die die negative Log-Likelihood der Vorhersagen aus der
  Kreuzvalidierung minimiert (Guo et al. 2017)
- `unsure_mask`: die Anteil-`share` Fragen mit der niedrigsten kalibrierten Wahrscheinlichkeit
- `ece`: Expected Calibration Error (gleich breite Klassen der höchsten Wahrscheinlichkeit)
"""

import math

import numpy as np
from scipy.optimize import minimize_scalar

EPS = 1e-7


def to_logits(probs: np.ndarray) -> np.ndarray:
    """Wahrscheinlichkeiten -> Logits (log p), für Verfahren ohne eigene Logits."""
    return np.log(np.clip(np.asarray(probs, dtype=float), EPS, 1.0))


def softmax(logits: np.ndarray, t: float = 1.0) -> np.ndarray:
    z = np.asarray(logits, dtype=float) / t
    z = z - z.max(axis=1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=1, keepdims=True)


def nll(logits: np.ndarray, y: np.ndarray, t: float = 1.0) -> float:
    """Mittlere negative Log-Likelihood; y = Klassenindex je Zeile."""
    p = softmax(logits, t)
    return float(-np.mean(np.log(np.clip(p[np.arange(len(y)), y], EPS, 1.0))))


def fit_temperature(logits: np.ndarray, y: np.ndarray, bounds: tuple = (0.05, 20.0)) -> float:
    """Temperatur T > 0 mit minimaler NLL (Suche auf log T)."""
    lo, hi = math.log(bounds[0]), math.log(bounds[1])
    res = minimize_scalar(lambda lt: nll(logits, y, math.exp(lt)), bounds=(lo, hi),
                          method="bounded", options={"xatol": 1e-6})  # fmt: skip
    return float(math.exp(res.x))


def unsure_threshold(pmax: np.ndarray, share: float) -> float:
    """Schwelle: die ceil(share · n)-kleinste höchste Wahrscheinlichkeit."""
    p = np.sort(np.asarray(pmax, dtype=float))
    k = max(1, math.ceil(share * len(p)))
    return float(p[k - 1])


def unsure_mask(pmax: np.ndarray, threshold: float) -> np.ndarray:
    """True = „unsicher“ (höchste kalibrierte Wahrscheinlichkeit ≤ Schwelle)."""
    return np.asarray(pmax, dtype=float) <= threshold


def ece(probs: np.ndarray, y: np.ndarray, n_bins: int = 10) -> float:
    """Expected Calibration Error: Σ_b n_b/n · |Trefferquote_b − mittlere Sicherheit_b|."""
    p = np.asarray(probs, dtype=float)
    conf = p.max(axis=1)
    correct = (p.argmax(axis=1) == np.asarray(y)).astype(float)
    bins = np.minimum((conf * n_bins).astype(int), n_bins - 1)
    total = 0.0
    for b in range(n_bins):
        m = bins == b
        if m.any():
            total += m.sum() / len(conf) * abs(correct[m].mean() - conf[m].mean())
    return float(total)
