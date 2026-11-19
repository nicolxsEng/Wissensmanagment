# Ergebnisse (Kurzfassung, AP13)

Erzeugt: 19.11.2026 13:55 aus `results/kennzahlen.json`. Beschreibend: Veränderungen und Abweichungen vom Trend, keine Ursachen. Hauptvergleich 2022 → 2024; 2025/2026 nur Bestätigung (kleine Fallzahlen).

## Datenbasis

- 2.013.828 Fragen aus 19 Oktober-Monaten 2008–2026; Oktober 2022: 105.739, 2024: 23.161, 2026: 949. Neue Fragetypen: 41 (2025), 67 (2026), getrennt berichtet (T9). Datenprüfung: `results/checks.md`.

## TF1 Umfang und Antwortverhalten

- **Fragen:** 2022 → 2023 −50,5 %, → 2024 −78,1 %; Abweichung vom Trend 2015–2022 −50,2 % (2023) bzw. −76,2 % (2024), jeweils unterhalb des Vorhersageintervalls (F01, F02, T2, T3).
- **Antwortverhalten 2022 → 2024:** unbeantwortet 27,5 % → 32,0 %; Antwort in 24 h 64,4 % → 55,8 %; akzeptierte Antwort 38,0 % → 33,0 %; Median der Wartezeit 0,9 → 2,6 h. Alle vier weichen 2024 außerhalb des Vorhersageintervalls vom Trend ab (F03, F04, T3); die Gegenprobe Score ≥ 1 zeigt dieselbe Richtung (F05).
- **Sichtbare Antwortende (A1):** 30.538 → 8.623 (−71,8 %), erkennbare Expert:innen −78,6 %; je 100 Fragen mehr Antwortende (28,9 → 37,2), Konzentration auf die aktivsten 10 % 58,0 % → 49,4 % (F07, T10).

## TF2 Grundlagen und Umgebung

- **Gruppen:** 155 Grundlagen- und 14 Umgebungs-Tags, die beide Kodiermodelle gleich einordneten (κ = 0,22, Kriterium 0,61 nicht erfüllt); ein drittes Modell bestätigte die Gruppen (κ = 0,85); keine menschliche Prüfung (T4, T5).
- **Index 2024 (2022 = 100):** Grundlagen 83,7, Umgebung 128,2, Abstand **+44,4** (2023: +29,2). Zufallsgruppen gleicher Größe erreichen das nur selten (Perzentil 99,6, p = 0,004); ohne einzelne Tags +27,3 (ohne azure) bis +53,6; Placebo 2019 → 2021 +3,1 (p = 0,51) (F08, F10, F13, T6).
- **Gegenproben:** Runde 1 +59,5, Kern +55,1, von der Prüfinstanz bestätigte Tags +44,7 – Richtung in allen Varianten gleich (T6).
- **Abweichung vom Trend 2024:** Grundlagen −22,2 % (unterhalb des Intervalls), Umgebung +5,9 % (innerhalb). Behaltensquote je Tag (Median): G 0,79, U 1,23 (F11, F12).
- **Ohne Tags (Fragetexte, AP10):** Klassifikator setfit mit Macro-F1 0,76 [0,56; 0,94] gegen den Modellkonsens. Anteil Umgebung (korrigiert) 28 % (2022) → 48 % (2024) (F14, F15, T7).
- **Antwortende je Gruppe (AP14), Index 2024:** Antwortende G 24,2, U 30,2; als Anteil an allen Antwortenden Abstand +21,3 (F23, T10).

## TF3 Inhalte

- **Textlänge ohne Code (Median):** 426 → 589 Zeichen (+38,3 %), oberhalb des Vorhersageintervalls; in beiden Gruppen (G 420 → 587, U 482 → 642) (F17).
- **KI-Tags:** Anteil 0,1 % → 0,7 % (2026: 1,8 %) (F18).
- **Themen:** nur 1 von 30 Themen von beiden Prüfmodellen bestätigt → nur als Hinweis. Größter Zuwachs T05 (+4,0 Pp.), größter Rückgang T04 (−3,4 Pp.), beide nicht bestätigt (F19, F20, T8).

## Grenzen, die bei jeder Aussage mitgelten

- Alle Einordnungen (Tags, Fragen, Themen) stammen von lokalen Sprachmodellen; keine Person hat sie geprüft (D30). Die Kodiermodelle stimmten nur gering bis mäßig überein (κ 0,22–0,55); ein drittes Modell bestätigte den Konsens (T4).
- Score, Schließung und `answer_count` sind heutige Werte; Antwortkennzahlen nutzen deshalb nur das 7-Tage-Fenster. 2025/2026 haben kleine Fallzahlen.
- Ein Oktober je Jahr; keine Vergleichsplattform. Literaturabgleich in `results/checks.md`.
