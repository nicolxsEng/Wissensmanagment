"""AP15/D37: Erwähnungen generativer KI in Titel, Text und Code (config/ai_mentions.txt)."""

import re
from functools import cache
from pathlib import Path

from sov import config

MENTIONS_FILE = config.CONFIG_DIR / "ai_mentions.txt"
_LEFT, _RIGHT = r"(?<![A-Za-z0-9_])", r"(?![A-Za-z0-9_])"


def load_patterns(path: Path = MENTIONS_FILE) -> list[str]:
    """Ausdrücke der Wortliste (ohne Kommentare und Leerzeilen)."""
    lines = path.read_text(encoding="utf-8").splitlines()
    return [s.strip() for s in lines if s.strip() and not s.lstrip().startswith("#")]


@cache
def compiled(path: Path = MENTIONS_FILE) -> re.Pattern:
    """Alle Ausdrücke als ein Muster, jeweils in Wortgrenzen, ohne Groß-/Kleinschreibung."""
    alts = "|".join(f"(?:{p})" for p in load_patterns(path))
    return re.compile(f"{_LEFT}(?:{alts}){_RIGHT}", re.IGNORECASE)


def scan_rows(rows: list[tuple]) -> list[dict]:
    """(question_id, year, title, body_text, body_code) -> nur Fragen mit Treffer."""
    out = []
    for qid, year, title, body, code in rows:
        terms = find_terms(title, body, code)
        if terms:
            out.append({"question_id": qid, "year": year, "terms": terms,
                        "im_titel": bool(find_terms(title))})  # fmt: skip
    return out


def context(title: str, body: str, code: str, width: int = 150) -> str:
    """Ausschnitt um den ersten Fund (Titel, dann Text, dann Code)."""
    pat = compiled(MENTIONS_FILE)
    for t in (title, body, code):
        m = pat.search(t or "")
        if m:
            return " ".join(t[max(0, m.start() - width): m.end() + width].split())
    return ""


def find_terms(*texts: str | None, path: Path = MENTIONS_FILE) -> list[str]:
    """Alle gefundenen Begriffe (klein geschrieben, ohne Doppelungen, in Fundreihenfolge)."""
    pat = compiled(path)
    seen: dict[str, None] = {}
    for t in texts:
        if t:
            for m in pat.finditer(t):
                seen.setdefault(m.group(0).lower(), None)
    return list(seen)
