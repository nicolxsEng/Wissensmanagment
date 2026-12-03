"""Tests für sov.calibration mit von Hand gerechneten Beispielen."""

import math

import numpy as np
import pytest

from sov.calibration import ece, fit_temperature, softmax, to_logits, unsure_mask, unsure_threshold


def test_softmax_temperature():
    p = softmax(np.array([[math.log(3), 0.0]]))
    assert p[0].tolist() == pytest.approx([0.75, 0.25])
    # T = 2: Logits halbiert -> exp(ln3/2) = √3 -> √3 / (√3 + 1)
    p2 = softmax(np.array([[math.log(3), 0.0]]), t=2.0)
    assert p2[0, 0] == pytest.approx(math.sqrt(3) / (math.sqrt(3) + 1))


def test_fit_temperature_hand():
    # Vier gleiche Logits (1, 0), drei davon Klasse 0: beste Wahrscheinlichkeit 3/4
    # -> 1/T = ln 3 -> T = 1/ln 3 ≈ 0,9102
    logits = np.array([[1.0, 0.0]] * 4)
    y = np.array([0, 0, 0, 1])
    assert fit_temperature(logits, y) == pytest.approx(1 / math.log(3), rel=1e-4)


def test_to_logits_roundtrip():
    probs = np.array([[0.2, 0.5, 0.3]])
    assert softmax(to_logits(probs))[0].tolist() == pytest.approx([0.2, 0.5, 0.3])


def test_unsure_threshold_and_mask():
    pmax = np.array([0.9, 0.5, 0.7, 0.6, 0.95, 0.8, 0.55, 0.99, 0.65, 0.85])
    thr = unsure_threshold(pmax, 0.2)  # ceil(0,2 · 10) = 2 -> zweitkleinster Wert 0,55
    assert thr == pytest.approx(0.55)
    assert np.flatnonzero(unsure_mask(pmax, thr)).tolist() == [1, 6]
    assert unsure_threshold(pmax, 0.1) == pytest.approx(0.5)  # ceil(1) = 1 -> kleinster Wert


def test_ece_hand():
    # Sicherheit 0,92 / 0,63 / 0,84 / 0,71, je eigene Klasse; richtig 1 / 0 / 1 / 1
    # ECE = (0,08 + 0,63 + 0,16 + 0,29) / 4 = 0,29
    probs = np.array([[0.92, 0.08], [0.63, 0.37], [0.84, 0.16], [0.29, 0.71]])
    y = np.array([0, 1, 0, 1])
    assert ece(probs, y) == pytest.approx(0.29)
