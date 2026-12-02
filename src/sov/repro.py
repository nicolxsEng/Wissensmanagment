"""AP17: Wiedergabe-Prüfungen (gleiche Labels auf zwei Rechnern, gleiche Vorhersagen bei zwei
Trainingsläufen). Reine Funktionen; Ein- und Ausgabe in `scripts/21_tf2_umgebung.py`.
"""

import json
from collections import Counter
from collections.abc import Iterable, Sequence


def latest_labels(lines: Iterable[str], prompt_hash: str) -> dict[str, tuple[str, str]]:
    """Letzte gültige Antwort je Eintrag aus einer JSONL-Datei von `sov.llm.run_task`.

    Nur Zeilen mit dem angegebenen Prompt-Hash und einer Kategorie zählen.
    -> {id: (kategorie, digest)}
    """
    out: dict[str, tuple[str, str]] = {}
    for line in lines:
        if not line.strip():
            continue
        r = json.loads(line)
        if r.get("prompt_hash") == prompt_hash and r.get("kategorie"):
            out[r["id"]] = (r["kategorie"], r.get("digest", ""))
    return out


def compare_labels(reference: dict[str, str], new: dict[str, str | None]) -> dict:
    """Vergleicht neue Labels mit Referenzlabels auf denselben Einträgen.

    Ungültige neue Antworten (None) zählen als ungleich und werden getrennt gezählt.
    Abweichungen als "Referenz→neu", z. B. {"G→U": 1}.
    """
    missing = set(new) - set(reference)
    if missing:
        raise KeyError(f"{len(missing)} Einträge ohne Referenzlabel")
    equal = sum(1 for k, v in new.items() if v == reference[k])
    invalid = sum(1 for v in new.values() if v is None)
    diffs = Counter(
        f"{reference[k]}→{v if v is not None else 'ungültig'}"
        for k, v in new.items()
        if v != reference[k]
    )
    return {
        "n": len(new),
        "gleich": equal,
        "anteil_gleich": equal / len(new) if new else float("nan"),
        "ungueltig": invalid,
        "abweichungen": dict(sorted(diffs.items())),
    }


def compare_runs(
    labels_a: Sequence[str],
    labels_b: Sequence[str],
    proba_a: Sequence[Sequence[float]],
    proba_b: Sequence[Sequence[float]],
) -> dict:
    """Zwei Vorhersageläufe auf denselben Texten: gleiche Labels, größte Abweichung der
    Wahrscheinlichkeiten, bitgleich ja/nein."""
    if len(labels_a) != len(labels_b) or len(proba_a) != len(proba_b):
        raise ValueError("Läufe haben unterschiedlich viele Vorhersagen")
    same = sum(1 for a, b in zip(labels_a, labels_b, strict=True) if a == b)
    max_diff = max(
        (abs(x - y) for ra, rb in zip(proba_a, proba_b, strict=True)
         for x, y in zip(ra, rb, strict=True)),
        default=0.0,
    )  # fmt: skip
    return {
        "n": len(labels_a),
        "labels_gleich": same,
        "max_abweichung_wahrscheinlichkeit": max_diff,
        "bitgleich": same == len(labels_a) and max_diff == 0.0,
    }
