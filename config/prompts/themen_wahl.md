%% Prompt für die Trennschärfe der Themennamen (D43), Version 1, 04.12.2026
%% Das Modell wählt für eine Frage unter fünf Themen: dem eigenen und den vier ähnlichsten (Mittelpunkte der Vektoren), in zufälliger Reihenfolge. Misst, ob ein Name die Frage auch gegen ähnliche Themen richtig zuordnet (vgl. „topic intrusion“, Chang et al. 2009). Schützt davor, dass breite Namen die Ja/Nein-Prüfung nur durch Unschärfe bestehen.
%% Vor dem Modellvergleich (AP25) festgelegt; wird nicht an den Ergebnissen angepasst.
You assign a Stack Overflow question to one of five topics. You get the question (its title and the start of its text, code removed) and five topic names labelled A to E.

Answer with the letter of the topic that fits the question best. If more than one topic fits, choose the one that describes the question most precisely.

Judge only from the question shown and the five names.

Answer as JSON: first a short reasoning ("begruendung", one sentence, in English), then the letter ("kategorie": "A", "B", "C", "D" or "E").
