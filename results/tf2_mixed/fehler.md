# Klassifikator der neuen TF2-Runde (AP20, D39)

Erzeugt: 03.12.2026 14:42. Referenz = Mehrheit von Qwen3.5-9B, Phi-4 und Ministral 3 (keine menschliche Prüfung, D40). „Abweichung“ = anderes Label als die Panel-Mehrheit (D39 Regel 11).

## Auswahl per Kreuzvalidierung (nur Pool)

Pool mit Mehrheit: 2832 Fragen; 5 Falten, Seed 20261116. Regel: höchster Macro-F1 der Kreuzvalidierung; bei Abstand < 0.01 das einfachere Verfahren (Reihenfolge tfidf, setfit, deberta).

| Kandidat | Macro-F1 Kreuzvalidierung [95-%-KI] | Macro-F1 Prüfmenge [95-%-KI] | Genauigkeit Prüfmenge | F1 G / U / S (Prüfmenge) | Temperatur | ECE vorher → nachher |
|---|---|---|---|---|---|---|
| TF-IDF + log. Regression (C=0.5) | 0,66 [0,62; 0,69] | 0,73 [0,68; 0,78] | 82,8 % | 0,87 / 0,77 / 0,55 | 0,30 | 0,259 → 0,014 |
| SetFit (mpnet) **(gewählt)** | 0,74 [0,71; 0,77] | 0,77 [0,72; 0,81] | 85,1 % | 0,89 / 0,79 / 0,63 | 2,36 | 0,154 → 0,015 |
| DeBERTa-v3-base (weiche Labels) | 0,74 [0,71; 0,76] | 0,75 [0,71; 0,79] | 84,1 % | 0,88 / 0,80 / 0,58 | 0,98 | 0,020 → 0,022 |

**Kriterium (b):** Macro-F1 des gewählten Verfahrens auf der Prüfmenge 0,77 → **erfüllt** (Schwelle 0,70). Kriterium (a) (`panel.md`): **erfüllt**.
**Rolle nach D39 Regel 8:** Hauptmessung für TF2 (Kriterien a und b erfüllt).

Jeder Kandidat wurde genau einmal auf der Prüfmenge ausgewertet (Sperrdatei `testlaeufe.json`); der Gewinner stand vorher fest. Die Werte der anderen Kandidaten sind nur berichtet.

## Abweichung von der Panel-Mehrheit auf der Prüfmenge (SetFit (mpnet))

| Gruppe | Fragen | abweichend | Anteil [95-%-KI] |
|---|---|---|---|
| alle | 1393 | 208 | 14,9 % [13,2 %; 16,9 %] |
| Zeitraum: 2015–2022 | 896 | 111 | 12,4 % [10,4 %; 14,7 %] |
| Zeitraum: 2023–2024 | 298 | 59 | 19,8 % [15,7 %; 24,7 %] |
| Zeitraum: 2025–2026 | 199 | 38 | 19,1 % [14,2 %; 25,1 %] |
| Panel: einstimmig (3:0) | 1033 | 75 | 7,3 % [5,8 %; 9,0 %] |
| Panel: Grenzfall (2:1) | 360 | 133 | 36,9 % [32,1 %; 42,0 %] |
| Klassifikator: sicher | 1281 | 161 | 12,6 % [10,9 %; 14,5 %] |
| Klassifikator: unsicher | 112 | 47 | 42,0 % [33,2 %; 51,2 %] |
| Länge: Q1 | 259 | 44 | 17,0 % [12,9 %; 22,0 %] |
| Länge: Q2 | 277 | 35 | 12,6 % [9,2 %; 17,1 %] |
| Länge: Q3 | 272 | 38 | 14,0 % [10,4 %; 18,6 %] |
| Länge: Q4 | 306 | 38 | 12,4 % [9,2 %; 16,6 %] |
| Länge: Q5 | 279 | 53 | 19,0 % [14,8 %; 24,0 %] |

Länge = Zeichen der Eingabe; Grenzen der Fünftel aus dem Pool: 606, 922, 1137, 1444.
Kalibrierung auf der Prüfmenge: ECE 0,008; als unsicher markiert: 8,0 % (Schwelle aus dem Pool: 0,802).
„Unsicher“ weicht nachweislich häufiger ab (Intervalle überlappen nicht): **ja** → Gegenprobe „unsichere 10 % weglassen“ gültig (D39 Regel 10).
