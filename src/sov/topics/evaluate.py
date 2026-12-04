"""D43: Kennzahlen des Modellvergleichs (AP25) und des Hauptlaufs.

„Richtig eingeordnet“ heißt: Die Frage hat ein Thema, und **beide** Prüfmodelle sagen, dass sie zum
Namen dieses Themas passt. Fragen ohne Thema (Ausreißer) und Themen mit dem Namen „unclear“ zählen
als nicht richtig eingeordnet. Fehlende Antworten (ungültig) zählen als „passt nicht“.
"""

import polars as pl

from sov import config
from sov.pruefung import wilson


def correct_share(rows: pl.DataFrame) -> dict:
    """rows: je Prüffrage `has_topic` (bool), `fit_a`, `fit_b` (bool oder null).

    Rückgabe: Anteil richtig eingeordnet (mit Wilson-Intervall), Abdeckung und Passung unter den
    Fragen mit Thema.
    """
    n = rows.height
    has = rows["has_topic"].fill_null(False)
    a = rows["fit_a"].fill_null(False)
    b = rows["fit_b"].fill_null(False)
    ok = has & a & b
    k, n_topic = int(ok.sum()), int(has.sum())
    lo, hi = wilson(k, n)
    return {
        "n": n,
        "richtig": k,
        "anteil_richtig": k / n if n else float("nan"),
        "ci_low": lo,
        "ci_high": hi,
        "abdeckung": n_topic / n if n else float("nan"),
        "passung_mit_thema": k / n_topic if n_topic else float("nan"),
        "passt_a_mit_thema": int((has & a).sum()) / n_topic if n_topic else float("nan"),
        "passt_b_mit_thema": int((has & b).sum()) / n_topic if n_topic else float("nan"),
    }


def topic_pass(checks: pl.DataFrame, min_fit: int = config.TOPIC_CHECK_MIN_FIT) -> pl.DataFrame:
    """checks: je Prüffrage `topic`, `fit_a`, `fit_b`. Bestanden (D27), wenn beide Modelle je
    mindestens `min_fit` der Prüffragen des Themas als passend einstufen."""
    return (
        checks.with_columns(pl.col("fit_a", "fit_b").fill_null(False))
        .group_by("topic")
        .agg(n=pl.len(), n_a=pl.col("fit_a").sum(), n_b=pl.col("fit_b").sum())
        .with_columns(bestanden=(pl.col("n_a") >= min_fit) & (pl.col("n_b") >= min_fit))
        .sort("topic")
    )


def unique_name_share(names: list[str]) -> float:
    """Anteil der Themen, deren Name (klein geschrieben, Leerraum zusammengefasst) nur einmal
    vorkommt; „unclear“ zählt nie als eindeutig."""
    norm = [" ".join(n.lower().split()) for n in names]
    counts = {n: norm.count(n) for n in set(norm)}
    if not norm:
        return float("nan")
    return sum(counts[n] == 1 and n != "unclear" for n in norm) / len(norm)


def pick_winner(
    table: pl.DataFrame, tie: float = config.D43_TIE_PP, guard: float = config.D43_GUARD_PP
) -> str:
    """Auswahlregel D43. (1) Wählbar sind nur Kandidaten, deren Trennschärfe (`wahl_mit_thema`)
    höchstens `guard` unter der besten liegt. (2) Unter ihnen gewinnt der höchste Anteil richtig
    eingeordneter Fragen; liegen die zwei besten weniger als `tie` auseinander, entscheidet der
    Anteil bestandener Themen, danach die Reihenfolge (kleinere Nummer = näher an D37)."""
    t = table
    if "wahl_mit_thema" in t.columns:
        t = t.filter(pl.col("wahl_mit_thema") >= pl.col("wahl_mit_thema").max() - guard)
    t = t.sort("anteil_richtig", descending=True)
    best, second = t.row(0, named=True), t.row(1, named=True) if t.height > 1 else None
    if second is None or best["anteil_richtig"] - second["anteil_richtig"] >= tie:
        return best["kandidat"]
    close = t.filter(pl.col("anteil_richtig") > best["anteil_richtig"] - tie)
    close = close.sort(["anteil_bestanden", "kandidat"], descending=[True, False])
    return close.row(0, named=True)["kandidat"]
