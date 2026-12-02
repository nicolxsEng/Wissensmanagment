# Ergebnisse (Kurzfassung, AP13)

Erzeugt: 03.12.2026 00:17 aus `results/kennzahlen.json`. Beschreibend: Veränderungen und Abweichungen vom Trend, keine Ursachen. Hauptvergleich 2022 → 2024; 2025/2026 nur Bestätigung (kleine Fallzahlen).

## Datenbasis

- 2.013.828 Fragen aus 19 Oktober-Monaten 2008–2026; Oktober 2022: 105.739, 2024: 23.161, 2026: 949. Neue Fragetypen: 41 (2025), 67 (2026), getrennt berichtet (T9). Datenprüfung: `results/checks.md`.

## TF1 Umfang und Antwortverhalten

- **Fragen:** 2022 → 2023 −50,5 %, → 2024 −78,1 %; Abweichung vom Trend 2015–2022 −50,2 % (2023) bzw. −76,2 % (2024), jeweils unterhalb des Vorhersageintervalls (F01, F02, T2, T3).
- **Antwortverhalten 2022 → 2024:** unbeantwortet 27,5 % → 32,0 %; Antwort in 24 h 64,4 % → 55,8 %; akzeptierte Antwort 38,0 % → 33,0 %; Median der Wartezeit 0,9 → 2,6 h. Alle vier weichen 2024 außerhalb des Vorhersageintervalls vom Trend ab (F03, F04, T3); die Gegenprobe Score ≥ 1 zeigt dieselbe Richtung (F05).
- **Antwortende:** 30.538 → 8.623 Konten mit mindestens einer Antwort (−71,8 %); je 100 Fragen 28,9 → 37,2 (F07, T10). Gezählt je Oktober, ohne Verfolgung einzelner Konten über Jahre.

## TF2 Grundlagen und Umgebung

- **Stand der Messung (D39):** TF2 wird als Einordnung je Frage aus Text + Tags neu gemessen (AP17–AP24, `docs/methode_tf2.md`). Bis dahin ist keine Messung die Hauptmessung: Tag-Gruppen, Fragetext (AP10, auch Abbildung F25) und Text + Tags (D35) sind Gegenproben.
- **Gruppen:** 155 Grundlagen- und 14 Umgebungs-Tags, die beide Kodiermodelle gleich einordneten (κ = 0,22, Kriterium 0,61 nicht erfüllt); ein drittes Modell stützte die Gruppen (κ = 0,85); keine menschliche Prüfung (T4, T5).
- **Beide Gruppen schrumpfen:** Fragen mit Grundlagen-Tag 56.056 → 10.282 (−81,7 %), mit Umgebungs-Tag 7.110 → 1.996 (−71,9 %); alle Fragen −78,1 %. Umgebungsfragen gehen um **9,7 Prozentpunkte** weniger stark zurück; ihr Anteil an allen Fragen steigt dadurch von 6,7 % auf 8,6 %, der der Grundlagenfragen sinkt von 53,0 % auf 44,4 % (F08, T6).
- **Einordnung der Differenz:** Zufallsgruppen gleicher Größe erreichen sie nur selten (p = 0,004); ohne einzelne Tags +6,0 (ohne azure) bis +11,7 Pp.; Placebo 2019 → 2021 +2,4 Pp. (p = 0,51). 2025/2026 schrumpfen beide Gruppen um 94 % oder mehr, die Differenz wird klein (+2,0 bzw. +0,1 Pp.) (F10, F13).
- **Gegenproben (Differenz in Pp.):** Runde 1 +13,0, Kern +12,1, von der Prüfinstanz gleich eingeordnete Tags +9,8; nur Fragen mit Score ≥ 1 deutlich kleiner (+2,7) – Richtung in allen Varianten gleich (T6).
- **Abweichung vom Trend 2024:** Grundlagen −22,2 % (unterhalb des Intervalls), Umgebung +5,9 % (innerhalb). Veränderung je Tag (Median): G −83 %, U −73 % (F11, F12).
- **Ohne Tags (Fragetexte, AP10):** Klassifikator setfit mit Macro-F1 0,76 [0,56; 0,94] gegen den Modellkonsens; Genauigkeit 88 % = Übereinstimmung mit dem Modellkonsens bei eindeutigen Fragen, Grenzfälle wurden nicht geprüft. Auf **alle 1.291.695 klassischen Fragen** 2015–2026 angewendet (D36, gezählt statt hochgerechnet): Anteil Umgebung 31 % (2022) → 46 % (2024), korrigiert 25 % → 45 %; Grundlagen 71.901 → 12.169 (−83 %, korrigiert −84 %), Umgebung 32.538 → 10.716 (−67 %, korrigiert −61 %). Die Abweichung des Klassifikators bleibt; die neu trainierten Modelle vergeben auf den Stichprobenfragen zu 98,2 % dasselbe Label wie im Stichprobenlauf. Text und Tags messen nicht dasselbe (Umgebung 31 % gegen 7 % der Fragen 2022), zeigen aber dieselbe Richtung (F14, F15, T7, T7c). **Sonstige** (keine konkrete Problemlösungsfrage) ist eng definiert; der Klassifikator vergibt S noch seltener als die Sprachmodelle, weil er S aus nur 16 Beispielen lernte. Gezählte S-Anteile sind deshalb zu niedrig.
- **Je Frage aus Text + Tags (D35):** Referenz aus Qwen/Phi-4 mit Tags (κ = 0,59, Prüfmodell κ = 0,90); bester Klassifikator SetFit (nur Text) mit Macro-F1 0,60 [0,56; 0,63], nur G/U 0,91 (3 S-Testfragen). Auf alle Fragen angewendet (D36, gezählt; ohne Korrektur, weil sie für D35 nicht bestimmt ist): Anteil Umgebung 27 % (2022) → 41 % (2024) (AP10 ebenfalls gezählt: 31 % → 46 %); Grundlagen −82 %, Umgebung −67 % (Differenz +15,2 Pp.; Wiedergabe 98,9 %). Rolle: nur Gegenprobe (Kriterien aus D35 nicht erfüllt); F24, T7b, T7c.
- **Antwortende je Gruppe:** auf Grundlagenfragen 19.137 → 4.626 (−75,8 %), auf Umgebungsfragen 3.062 → 924 (−69,8 %) (T10).

## TF3 Inhalte

- **Textlänge ohne Code (Median):** 426 → 589 Zeichen (+38,3 %), oberhalb des Vorhersageintervalls; in beiden Gruppen (G 420 → 587, U 482 → 642) (F17).
- **KI-Tags:** Anteil 0,1 % → 0,7 % (2026: 1,8 %) (F18).
- **Themen:** nur 1 von 30 Themen von beiden Prüfmodellen bestätigt → nur als Hinweis. Größter Zuwachs T05 (+4,0 Pp.), größter Rückgang T04 (−3,4 Pp.), beide nicht bestätigt (F19, F20, T8).

## Grenzen, die bei jeder Aussage mitgelten

- Alle Einordnungen (Tags, Fragen, Themen) stammen von lokalen Sprachmodellen; keine Person hat sie geprüft (D30). Die Kodiermodelle stimmten nur gering bis mäßig überein (κ 0,22–0,55); ein drittes Modell stützte den Konsens, geprüft nur an eindeutigen Fällen (T4). Die Testmengen der Klassifikatoren enthielten nur Fragen, bei denen beide Kodiermodelle einig waren; bei Grenzfällen weicht der Klassifikator häufiger ab (`docs/methode_tf2.md`).
- Score, Schließung und `answer_count` sind heutige Werte; Antwortkennzahlen nutzen deshalb nur das 7-Tage-Fenster. 2025/2026 haben kleine Fallzahlen.
- Ein Oktober je Jahr; keine Vergleichsplattform. Literaturabgleich in `results/checks.md`.
