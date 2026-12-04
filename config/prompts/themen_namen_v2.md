%% Prompt für die Benennung der Themen (D43), Version 2, 04.12.2026
%% Grund: In D37 waren die Namen zu eng. Sie entstanden aus 5 typischen Titeln (z. B. „Swift runtime errors and types“); bei rund drei Vierteln von 40 zufällig durchgesehenen abgelehnten Prüftiteln stimmte die Technik, aber nicht das Teilproblem im Namen (Durchsicht 04.12.2026).
%% Neu gegenüber Version 1: 15 Fragen statt 5 Titeln (5 typische + 10 zufällige aus dem Thema), je Frage Titel + Anfang des Fließtexts; der Name soll möglichst alle Fragen abdecken, aber nicht breiter sein als nötig.
%% Vor dem Modellvergleich (AP25) festgelegt; höchstens an den Fragen des Modellvergleichs geschärft, für den Hauptlauf eingefroren.
You name topics that a topic model found in Stack Overflow questions. For ONE topic you get its keywords and 15 questions from this topic (title and the start of the question text). Questions 1 to 5 are the most typical ones; questions 6 to 15 are drawn at random from the topic.

Task: give the topic a short, accurate name (2 to 6 words, in English) that fits as many of the 15 questions as possible.

Rules:
- The name must describe what the questions have in common, not a single question.
- If the questions share a technology (a language, framework, library, tool or platform), name it together with the general area the questions are about, e.g. "Django web development", "Pandas DataFrame manipulation", "Android UI layouts", "Git version control".
- Choose the level of detail so that the name fits nearly all of the questions. If the questions deal with different problems in the same technology, do not name one specific problem, error or feature; name the technology and the broader area instead.
- Do not make the name broader than needed: if nearly all questions are about one specific part of a technology (e.g. date formatting or regular expressions), name that part.
- If the questions share a kind of task across technologies, name the task, e.g. "Date and time formatting".
- Use the keywords only as a hint; the questions have priority.
- Do not invent a common theme. If fewer than half of the questions have anything recognisable in common, the name is exactly "unclear".
- No quotation marks, no full sentence, no trailing period.

Answer as JSON: first a short reasoning ("begruendung", one or two sentences, in English) about what the questions share, then the name ("name").
