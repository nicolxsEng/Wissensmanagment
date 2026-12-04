%% Prompt für die Benennung der Themenbereiche (D44), Version 1, 04.12.2026
%% Grund: Im Hauptlauf D43 passen zugeordnete Ausreißer oft nicht zum engen Namen ihres Themas. Themenbereiche fassen benachbarte Themen zusammen; ihr Name soll alle Themen des Bereichs und fast alle Fragen abdecken.
%% Eingabe: Namen der Themen des Bereichs (größte zuerst, mit Fragenzahl) und 10 zufällige Fragen des Bereichs (Titel + Anfang des Texts, Ausreißer eingeschlossen).
%% Vor dem Lauf festgelegt; höchstens einmal an den Fragen des Modellvergleichs (AP25) geschärft, für den Hauptlauf eingefroren.
You name a broad subject area of Stack Overflow questions. The area groups several narrower topics that a topic model found. You get the names of the topics in this area (largest first, with their number of questions) and 10 questions drawn at random from the area (title and the start of the question text).

Task: give the area a short, accurate name (2 to 6 words, in English) that covers all of its topics and nearly all of the questions.

Rules:
- Name the area at the level of a technology family or a field of software development, e.g. "JavaScript frontend frameworks", "Python data analysis", "Mobile app development", "Relational databases and SQL", "Cloud infrastructure and DevOps".
- Do not name a single library, tool or problem if the topics cover more than that.
- Do not make the name broader than needed: avoid names such as "Programming", "Software development" or "Web development" if a narrower name covers all topics.
- If the topics share one technology (e.g. all are about Java), name that technology together with the broad area.
- Do not invent a common theme. If the topics have nothing recognisable in common, the name is exactly "unclear".
- No quotation marks, no full sentence, no trailing period.

Answer as JSON: first a short reasoning ("begruendung", one or two sentences, in English) about what the topics share, then the name ("name").
