"""Tests für die reinen Hilfen des DeBERTa-Kandidaten (Hand-Beispiele)."""

import numpy as np
import pytest

from sov.classify.candidates import _reorder
from sov.classify.encoder import class_weights, one_hot


def test_class_weights_hand():
    # n = 6, K = 3: G 3 -> 6/9, U 2 -> 6/6, S 1 -> 6/3
    w = class_weights(["G", "G", "G", "U", "U", "S"])
    assert w.tolist() == pytest.approx([2 / 3, 1.0, 2.0])
    assert class_weights(["G", "U"]).tolist() == pytest.approx([2 / 3, 2 / 3, 1.0])  # S fehlt -> 1


def test_one_hot():
    assert one_hot(["U", "S"]).tolist() == [[0, 1, 0], [0, 0, 1]]


def test_reorder_alphabetical_to_gus():
    p = np.array([[0.1, 0.2, 0.7]])  # Spalten G, S, U
    assert np.allclose(_reorder(p, ["G", "S", "U"]), [[0.1, 0.7, 0.2]])
