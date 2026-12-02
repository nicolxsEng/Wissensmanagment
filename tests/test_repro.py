"""AP17: Wiedergabe-Prüfungen an Hand-Beispielen."""

import importlib
import json

import pytest

from sov import config
from sov.repro import compare_labels, compare_runs, latest_labels


def _line(i, kat, h="abc", digest="d1"):
    return json.dumps({"id": i, "prompt_hash": h, "kategorie": kat, "digest": digest})


def test_latest_labels_takes_last_valid_with_hash():
    lines = [
        _line("F1", "G"),
        _line("F1", "U"),  # später, gilt
        _line("F2", None),  # ungültig, zählt nicht
        _line("F2", "S", h="alt"),  # anderer Prompt, zählt nicht
        _line("F3", "G", digest="d2"),
        "",
    ]
    assert latest_labels(lines, "abc") == {"F1": ("U", "d1"), "F3": ("G", "d2")}


def test_compare_labels_by_hand():
    ref = {"a": "G", "b": "U", "c": "G", "d": "S"}
    new = {"a": "G", "b": "G", "c": None, "d": "S"}
    res = compare_labels(ref, new)
    # gleich: a, d -> 2 von 4; ungültig: c; Abweichungen: U→G (b), G→ungültig (c)
    assert res["n"] == 4 and res["gleich"] == 2 and res["anteil_gleich"] == 0.5
    assert res["ungueltig"] == 1
    assert res["abweichungen"] == {"G→ungültig": 1, "U→G": 1}


def test_compare_labels_needs_reference():
    with pytest.raises(KeyError):
        compare_labels({"a": "G"}, {"a": "G", "b": "U"})


def test_compare_runs_identical_and_different():
    la, pa = ["G", "U"], [[0.7, 0.2, 0.1], [0.1, 0.1, 0.8]]
    same = compare_runs(la, la, pa, pa)
    assert same["bitgleich"] and same["labels_gleich"] == 2
    assert same["max_abweichung_wahrscheinlichkeit"] == 0.0
    pb = [[0.7, 0.2, 0.1], [0.1, 0.15, 0.75]]
    diff = compare_runs(la, ["G", "U"], pa, pb)
    # größte Abweichung |0,8 − 0,75| = 0,05; Labels gleich, aber nicht bitgleich
    assert diff["labels_gleich"] == 2 and not diff["bitgleich"]
    assert diff["max_abweichung_wahrscheinlichkeit"] == pytest.approx(0.05)


def test_ollama_url_accepts_host_without_scheme(monkeypatch):
    try:
        monkeypatch.setenv("OLLAMA_HOST", "127.0.0.1:11435")
        assert importlib.reload(config).OLLAMA_URL == "http://127.0.0.1:11435"
        monkeypatch.setenv("OLLAMA_HOST", "http://127.0.0.1:11435")
        assert importlib.reload(config).OLLAMA_URL == "http://127.0.0.1:11435"
    finally:
        monkeypatch.undo()
        importlib.reload(config)
