# Einordnung je Frage aus Text + Tags (D35)

Erzeugt: 30.11.2026 01:26. Die bisherige Messung (Tag-Gruppen; Text ohne Tags, `results/classify/bericht.md`) bleibt unverändert bestehen.

## Referenz (LLM-Konsens mit Tags)

- κ qwen3.5:9b ↔ phi4:14b: 0,59 [0,52; 0,65] (ohne Tags: 0,55)
- Konsens: 477 Fragen
- Prüfung Ministral 3 (100 Fragen): κ = 0,90 → bestätigt

## Kandidaten auf der gesperrten Testmenge (je einmal)

| Kandidat | Eingabe | Macro-F1 [95-%-KI] | Genauigkeit | F1 G | F1 U | F1 S |
|---|---|---|---|---|---|---|
| setfit_ohne_tags | nur Text | 0,60 [0,56; 0,63] | 89% | 0,92 | 0,87 | 0,00 |
| setfit_tags | Text + Tags | 0,60 [0,55; 0,63] | 89% | 0,93 | 0,87 | 0,00 |
| tfidf_tags | Text + Tags | 0,55 [0,50; 0,59] | 83% | 0,87 | 0,76 | 0,00 |
| tag_regel | nur Tags | 0,40 [0,33; 0,46] | 71% | 0,81 | 0,38 | 0,00 |

Gewinner: **setfit_ohne_tags** (Macro-F1 0,60); Kriterium 0,70 NICHT erfüllt.
**Rolle nach D35:** nur Gegenprobe (Kriterien nicht erfüllt); Tag-Gruppen und Text ohne Tags bleiben Gegenproben.

Zur Einordnung (beschreibend, ändert die Regel nicht): Nur G und U (ohne die 3 S-Testfragen) erreicht der Gewinner Macro-F1 0,91 (Text ohne Tags, AP10: 0,89). Der Abstand zum Kriterium entsteht fast ganz in S: Bei so wenigen S-Testfragen entscheidet jede einzelne über F1 S zwischen 0 und 1.

## Anteile je Jahr, im Vergleich zur Messung aus AP10

D35 = Klassifikator, trainiert auf der Referenz mit Tags; AP10 = Klassifikator, trainiert auf der Referenz ohne Tags (unverändert). Beide auf denselben 2.000 Fragen je Jahr.

**Korrektur nach Forman (2008) nicht bestimmt:** Der Gewinner hat auf der Testmenge für mindestens eine Kategorie keine einzige Frage richtig erkannt (Trefferquote G 73/78, U 37/42, S 0/3). Dann ist die Korrekturmatrix singulär, korrigierte Anteile wären beliebig. Berichtet werden deshalb nur **rohe** Anteile, zum Vergleich auch für AP10 roh.

| Jahr | G D35 (roh) | U D35 (roh) | S D35 (roh) | G AP10 (roh) | U AP10 (roh) |
|---|---|---|---|---|---|
| 2015 | 72,2 % | 26,9 % | 0,9 % | 67,9 % | 30,4 % |
| 2016 | 73,4 % | 25,4 % | 1,2 % | 68,6 % | 29,4 % |
| 2017 | 72,1 % | 26,7 % | 1,2 % | 68,3 % | 29,8 % |
| 2018 | 73,9 % | 25,1 % | 1,0 % | 68,8 % | 29,8 % |
| 2019 | 75,2 % | 23,8 % | 1,0 % | 69,9 % | 28,8 % |
| 2020 | 74,1 % | 25,2 % | 0,7 % | 69,0 % | 29,5 % |
| 2021 | 74,0 % | 25,4 % | 0,6 % | 69,2 % | 29,4 % |
| 2022 | 71,4 % | 28,1 % | 0,6 % | 66,0 % | 32,7 % |
| 2023 | 62,6 % | 36,4 % | 0,9 % | 56,5 % | 41,8 % |
| 2024 | 57,0 % | 42,5 % | 0,5 % | 50,0 % | 49,0 % |
| 2025 | 52,8 % | 47,0 % | 0,1 % | 44,1 % | 55,4 % |
| 2026 | 54,9 % | 44,3 % | 0,8 % | 48,3 % | 50,2 % |
