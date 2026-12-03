# Panel der neuen TF2-Runde (AP19, D39, D40)

Erzeugt: 03.12.2026 10:49 · Prompt `fragen_tags` (2dfc55201c82) · 4250 Fragen (Pool 2.850, Prüfmenge 1.400) · Projekt-Server auf dem PC (AP17). Alle Labels stammen von Sprachmodellen; keine Person hat sie geprüft (D30, D40).

## Ungültige Antworten

qwen3.5:9b 0 (0,00 %), phi4:14b 0 (0,00 %), ministral-3:14b 1 (0,02 %); viertes Modell 0 von 1400.

## Übereinstimmung im Panel (nur berichtet, D39 Regel 7)

| Menge | n | Fleiss-κ | Krippendorffs α | Gwets AC1 |
|---|---|---|---|---|
| alle | 4249 | 0,64 | 0,64 | 0,76 |
| 2015–2022 | 2799 | 0,64 | 0,64 | 0,78 |
| 2023–2024 | 775 | 0,62 | 0,62 | 0,73 |
| 2025–2026 | 675 | 0,61 | 0,61 | 0,72 |

## Verteilung je Modell und Mehrheit (alle Fragen)

| | G | U | S |
|---|---|---|---|
| qwen3.5:9b | 2678 | 1446 | 126 |
| phi4:14b | 2576 | 1505 | 169 |
| ministral-3:14b | 2749 | 1278 | 222 |
| Mehrheit | 2679 | 1382 | 164 |

Sicherheit: einstimmig (`3:0`) 3122, Grenzfall (`2:1`) 1103, ohne Mehrheit 25.

| Jahr | Fragen | Grenzfälle | Anteil | ohne Mehrheit |
|---|---|---|---|---|
| 2015 | 337 | 80 | 23,7 % | 3 |
| 2016 | 337 | 91 | 27,0 % | 0 |
| 2017 | 338 | 89 | 26,3 % | 2 |
| 2018 | 338 | 77 | 22,8 % | 2 |
| 2019 | 337 | 85 | 25,2 % | 1 |
| 2020 | 337 | 65 | 19,3 % | 2 |
| 2021 | 338 | 85 | 25,1 % | 3 |
| 2022 | 438 | 105 | 24,0 % | 2 |
| 2023 | 337 | 88 | 26,1 % | 2 |
| 2024 | 438 | 140 | 32,0 % | 1 |
| 2025 | 337 | 98 | 29,1 % | 5 |
| 2026 | 338 | 100 | 29,6 % | 2 |

## Wiedergabe: PC gegen Mac auf den 450 alten Trainingsfragen

- qwen3.5:9b: 370/450 gleich (82,2 %)
- phi4:14b: 441/450 gleich (98,0 %)
- ministral-3:14b: 431/450 gleich (95,8 %)

## Gültigkeit der Referenz: viertes Modell (gemma4:12b) auf der Prüfmenge (D40)

- Prüffragen 1400, davon ohne Panel-Mehrheit 7.
- **Kriterium (a): κ(viertes Modell, Panel-Mehrheit) = 0,69 [0,65; 0,72]**, Übereinstimmung 83,6 %, n = 1393 (substanziell) → **erfüllt** (Schwelle 0,61).
- nur `3:0`: κ = 0,82 [0,79; 0,86], n = 1033
- nur `2:1`: κ = 0,34 [0,26; 0,42], n = 360
- 2015–2022: κ = 0,69 [0,64; 0,73], n = 896
- 2023–2024: κ = 0,69 [0,61; 0,76], n = 298
- 2025–2026: κ = 0,65 [0,55; 0,75], n = 199
- Zum Vergleich κ jedes Panel-Modells allein gegen das vierte Modell: qwen3.5:9b 0,61, phi4:14b 0,65, ministral-3:14b 0,66

| Panel \ viertes Modell | G | U | S |
|---|---|---|---|
| G | 718 | 131 | 39 |
| U | 31 | 407 | 23 |
| S | 5 | 0 | 39 |

Sprache (D39 Regel 11, D40): „Übereinstimmung mit einem unabhängigen Modell“, keine Fehlerquote.
