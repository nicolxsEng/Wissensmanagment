"""Themenbereiche (D44): Gruppierung der Themen, Nummerierung, Eingabe für die Benennung."""

import numpy as np

from sov.topics.areas import area_labels, area_naming_text, relabel_by_size


def test_area_labels_two_groups():
    # zwei klar getrennte Richtungen; Länge der Vektoren spielt keine Rolle (normiert)
    c = np.array([[1.0, 0.0], [0.99, 0.1], [0.0, 2.0], [0.1, 0.99], [5.0, 0.2]])
    lab = area_labels(c, 2)
    assert lab[0] == lab[1] == lab[4]
    assert lab[2] == lab[3]
    assert lab[0] != lab[2]


def test_relabel_by_size():
    area = np.array([0, 0, 1, 2, 2])
    sizes = np.array([10, 5, 100, 1, 1])  # Bereich 1: 100, Bereich 0: 15, Bereich 2: 2
    assert relabel_by_size(area, sizes).tolist() == [1, 1, 0, 2, 2]
    # gleich große Bereiche: alte Nummer entscheidet
    assert relabel_by_size(np.array([1, 0]), np.array([3, 3])).tolist() == [1, 0]


def test_area_naming_text():
    txt = area_naming_text([("Small", 5), ("Big", 2000), ("Mid", 50)], [("T1", "b1"), ("T2", "")],
                           max_topics=2)  # fmt: skip
    assert txt.splitlines()[:4] == [
        "Topics in this area (largest first):",
        "- Big (2,000 questions)",
        "- Mid (50 questions)",
        "- … and 1 smaller topics",
    ]
    assert "Question 1: T1\nb1" in txt
    assert txt.endswith("Question 2: T2")
