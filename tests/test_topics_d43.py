"""D43: Eingabe aus Titel + Text und Kennzahlen des Modellvergleichs (von Hand nachgerechnet)."""

import polars as pl

from sov.topics.evaluate import correct_share, pick_winner, topic_pass, unique_name_share
from sov.topics.text_input import body_excerpt, question_text


def test_body_excerpt_removes_code_and_whitespace():
    assert body_excerpt("I get [CODE] when\n\n running  [CODE]", 100) == "I get when running"
    assert body_excerpt(None, 10) == ""
    assert body_excerpt("[CODE]", 10) == ""


def test_body_excerpt_cuts_at_word_boundary():
    s = "aaaa bbbb cccc"  # 14 Zeichen
    assert body_excerpt(s, 12) == "aaaa bbbb"  # Leerzeichen an Stelle 9 >= 12 - 30
    assert len(body_excerpt("x" * 50, 20)) == 20  # kein Leerzeichen: harter Schnitt
    long_word = "a " + "b" * 60
    assert body_excerpt(long_word, 40) == long_word[:40]  # Wortgrenze zu weit weg (Stelle 1)


def test_question_text():
    assert question_text("Title?", "Body [CODE] text", 100) == "Title?\nBody text"
    assert question_text("Title?", "[CODE]", 100) == "Title?"


def test_correct_share_by_hand():
    rows = pl.DataFrame(
        {
            "has_topic": [True, True, True, True, False],
            "fit_a": [True, True, False, None, None],
            "fit_b": [True, False, False, True, None],
        }
    )
    r = correct_share(rows)
    # nur Zeile 1 richtig: 1 von 5; Abdeckung 4/5; Passung mit Thema 1/4
    assert r["richtig"] == 1 and r["n"] == 5
    assert r["anteil_richtig"] == 0.2
    assert r["abdeckung"] == 0.8
    assert r["passung_mit_thema"] == 0.25
    assert r["passt_a_mit_thema"] == 0.5  # Zeilen 1, 2
    assert r["passt_b_mit_thema"] == 0.5  # Zeilen 1, 4
    assert r["ci_low"] < 0.2 < r["ci_high"]


def test_topic_pass_by_hand():
    checks = pl.DataFrame(
        {
            "topic": ["A"] * 10 + ["B"] * 10,
            "fit_a": [True] * 8 + [False] * 2 + [True] * 10,
            "fit_b": [True] * 9 + [None] + [True] * 7 + [False] * 3,
        }
    )
    t = topic_pass(checks, min_fit=8)
    assert t["n_a"].to_list() == [8, 10]
    assert t["n_b"].to_list() == [9, 7]
    assert t["bestanden"].to_list() == [True, False]


def test_pick_winner():
    t = pl.DataFrame(
        {
            "kandidat": ["K1", "K2", "K3"],
            "anteil_richtig": [0.30, 0.70, 0.68],
            "anteil_bestanden": [0.1, 0.5, 0.6],
        }
    )
    assert pick_winner(t, tie=0.03) == "K3"  # K2 und K3 gleichauf, K3 mehr bestanden
    assert pick_winner(t, tie=0.01) == "K2"  # klarer Abstand
    t2 = t.with_columns(anteil_bestanden=pl.lit(0.5))
    assert pick_winner(t2, tie=0.03) == "K2"  # wieder gleich: kleinere Nummer


def test_pick_winner_guard():
    t = pl.DataFrame(
        {
            "kandidat": ["K1", "K2", "K3"],
            "anteil_richtig": [0.30, 0.80, 0.60],
            "anteil_bestanden": [0.1, 0.5, 0.4],
            "wahl_mit_thema": [0.70, 0.55, 0.68],
        }
    )
    # K2 hat die meisten richtigen, aber 15 Punkte weniger Trennschärfe als K1 → scheidet aus
    assert pick_winner(t, tie=0.03, guard=0.10) == "K3"
    assert pick_winner(t, tie=0.03, guard=0.20) == "K2"


def test_unique_name_share():
    names = ["Django web development", "django  Web development", "Git", "unclear", "Pandas"]
    # Django doppelt, unclear nie eindeutig → Git und Pandas: 2 von 5
    assert unique_name_share(names) == 0.4
    assert unique_name_share(["unclear"]) == 0.0
