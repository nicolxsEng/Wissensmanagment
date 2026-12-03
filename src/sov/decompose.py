"""AP23 (D39 Regel 10): Zerlegung der Veränderung eines Anteils nach Kitagawa (1955).

Gesamtanteil P_t = Σ_g w_gt · p_gt (w = Gewicht der Gruppe g im Jahr t, Summe 1; p = Anteil
innerhalb der Gruppe). Veränderung P_2 − P_1 = zwischen + innerhalb mit
    zwischen  = Σ_g (w_g2 − w_g1) · (p_g1 + p_g2) / 2   (andere Mischung der Gruppen)
    innerhalb = Σ_g (p_g2 − p_g1) · (w_g1 + w_g2) / 2   (andere Anteile in den Gruppen)
Fehlt eine Gruppe in einem Jahr (w = 0), gilt dort p = p des anderen Jahres: Ihr Beitrag zählt
dann ganz als „zwischen“. Beide Teile ergeben exakt die Gesamtänderung.

Gruppen „Tags“: jede Frage zählt zu gleichen Teilen zu ihren Kandidaten-Tags; Fragen ohne
Kandidaten-Tag bilden eine eigene Gruppe. Reine Funktionen; Tests in tests/test_decompose.py.
"""

from collections.abc import Iterable, Sequence

import numpy as np
import polars as pl

NO_TAG = "(ohne Kandidaten-Tag)"


def kitagawa(w1: np.ndarray, p1: np.ndarray, w2: np.ndarray, p2: np.ndarray) -> dict:
    w1, w2 = np.asarray(w1, dtype=float), np.asarray(w2, dtype=float)
    p1, p2 = np.asarray(p1, dtype=float).copy(), np.asarray(p2, dtype=float).copy()
    p1 = np.where(w1 > 0, p1, p2)
    p2 = np.where(w2 > 0, p2, p1)
    p1, p2 = np.nan_to_num(p1), np.nan_to_num(p2)
    between = float(((w2 - w1) * (p1 + p2) / 2).sum())
    within = float(((p2 - p1) * (w1 + w2) / 2).sum())
    total = float((w2 * p2).sum() - (w1 * p1).sum())
    return {"gesamt": total, "zwischen": between, "innerhalb": within}


def tag_group_table(
    df: pl.DataFrame, candidates: Iterable[str], target: str = "is_u"
) -> pl.DataFrame:
    """df: year, tags (Liste), <target> (bool). -> year, gruppe, gewicht, anteil (Ziel in Gruppe).

    Gewicht = Summe der Bruchteile (1 / Zahl der Kandidaten-Tags der Frage), als Anteil am Jahr.
    """
    cand = list(candidates)
    d = df.with_columns(
        ct=pl.col("tags").list.eval(pl.element().filter(pl.element().is_in(cand)))
    ).with_columns(
        ct=pl.when(pl.col("ct").list.len() == 0).then(pl.lit([NO_TAG])).otherwise(pl.col("ct"))
    ).with_columns(f=1.0 / pl.col("ct").list.len())  # fmt: skip
    long = d.select("year", "ct", "f", pl.col(target).cast(pl.Float64).alias("t")).explode("ct")
    g = long.group_by("year", "ct").agg(gewicht=pl.col("f").sum(),
                                        ziel=(pl.col("f") * pl.col("t")).sum())  # fmt: skip
    tot = g.group_by("year").agg(n=pl.col("gewicht").sum())
    return (
        g.join(tot, on="year")
        .select("year", pl.col("ct").alias("gruppe"),
                (pl.col("gewicht") / pl.col("n")).alias("gewicht"),
                (pl.col("ziel") / pl.col("gewicht")).alias("anteil"))
        .sort("year", "gruppe")
    )  # fmt: skip


def decompose_years(table: pl.DataFrame, y1: int, y2: int) -> dict:
    """Kitagawa zwischen zwei Jahren aus einer Tabelle year, gruppe, gewicht, anteil."""
    a = table.filter(pl.col("year") == y1).select("gruppe", "gewicht", "anteil")
    b = table.filter(pl.col("year") == y2).select("gruppe", "gewicht", "anteil")
    j = a.join(b, on="gruppe", how="full", suffix="_2", coalesce=True).fill_null(0.0)
    j = j.with_columns(
        anteil=pl.when(pl.col("gewicht") > 0).then("anteil").otherwise(None),
        anteil_2=pl.when(pl.col("gewicht_2") > 0).then("anteil_2").otherwise(None),
    )
    p1 = j["anteil"].fill_null(np.nan).to_numpy()
    p2 = j["anteil_2"].fill_null(np.nan).to_numpy()
    return kitagawa(j["gewicht"].to_numpy(), p1, j["gewicht_2"].to_numpy(), p2)


def quantile_groups(values: Sequence[float], cuts: Sequence[float]) -> list[str]:
    """Fünftel nach festen Grenzen (z. B. aus dem Basisjahr): Q1 … Q5."""
    idx = np.searchsorted(np.asarray(cuts, dtype=float), np.asarray(values, dtype=float),
                          side="right")  # fmt: skip
    return [f"Q{i + 1}" for i in idx]
