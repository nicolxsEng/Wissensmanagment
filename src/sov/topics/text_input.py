"""D43: Eingabe der Themenmodelle aus Titel + Anfang des Fließtexts (ohne Code)."""

CODE_PLACEHOLDER = "[CODE]"


def body_excerpt(body: str | None, max_chars: int) -> str:
    """Fließtext ohne [CODE]-Platzhalter, Leerraum zusammengefasst, auf höchstens `max_chars`
    Zeichen gekürzt; wenn möglich an einer Wortgrenze (innerhalb der letzten 30 Zeichen)."""
    s = " ".join((body or "").replace(CODE_PLACEHOLDER, " ").split())
    if len(s) <= max_chars:
        return s
    cut = s[:max_chars]
    space = cut.rfind(" ")
    return cut[:space] if space > 0 and space >= max_chars - 30 else cut


def question_text(title: str, body: str | None, max_chars: int) -> str:
    """Titel, Zeilenumbruch, Anfang des Fließtexts; ohne Fließtext nur der Titel."""
    b = body_excerpt(body, max_chars)
    return f"{title}\n{b}" if b else title
