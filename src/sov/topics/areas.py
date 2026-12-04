"""Themenbereiche (D44): benachbarte Themen zu breiteren Bereichen zusammenfassen.

Die Themen bleiben erhalten; jeder Bereich ist eine feste Menge von Themen. Gruppiert werden die
Mittelpunkte der Themen (Ward-Verfahren auf normierten Vektoren, ohne Zufall).
"""

import numpy as np


def area_labels(centroids: np.ndarray, n_areas: int) -> np.ndarray:
    """Bereich je Thema (0 … n_areas−1) aus den Mittelpunkten der Themen.

    Ward auf L2-normierten Vektoren: der euklidische Abstand normierter Vektoren ist eine
    monotone Funktion des Kosinus, Ward liefert ausgewogenere Gruppen als „average“.
    """
    from sklearn.cluster import AgglomerativeClustering  # noqa: PLC0415

    x = centroids / np.linalg.norm(centroids, axis=1, keepdims=True)
    return AgglomerativeClustering(n_clusters=n_areas, linkage="ward").fit_predict(x)


def relabel_by_size(area_of_topic: np.ndarray, topic_sizes: np.ndarray) -> np.ndarray:
    """Bereiche nach Fragenzahl absteigend neu nummerieren (0 = größter Bereich);
    bei gleicher Größe entscheidet die alte Nummer."""
    areas = np.unique(area_of_topic)
    size = {a: int(topic_sizes[area_of_topic == a].sum()) for a in areas}
    order = sorted(areas, key=lambda a: (-size[a], a))
    new = {a: i for i, a in enumerate(order)}
    return np.array([new[a] for a in area_of_topic], dtype=np.int64)


def area_naming_text(
    members: list[tuple[str, int]], examples: list[tuple[str, str]], max_topics: int = 25
) -> str:
    """Eingabe für den Prompt `bereiche_namen`: Themen (Name, Fragen; größte zuerst, höchstens
    `max_topics`) und Beispielfragen (Titel, Textanfang)."""
    top = sorted(members, key=lambda m: -m[1])[:max_topics]
    lines = ["Topics in this area (largest first):"]
    lines += [f"- {name} ({n:,} questions)" for name, n in top]
    if len(members) > max_topics:
        lines.append(f"- … and {len(members) - max_topics} smaller topics")
    lines += ["", "Example questions:"]
    for i, (title, body) in enumerate(examples, 1):
        lines.append(f"Question {i}: {title}" + (f"\n{body}" if body else ""))
        lines.append("")
    return "\n".join(lines).rstrip()
