**T7** Vergleich der Klassifikationsverfahren auf der gesperrten Testmenge

| Verfahren | Macro-F1 [95-%-KI] | Genauigkeit | F1 G | F1 U | F1 S | Testfragen |
|---|---|---|---|---|---|---|
| SetFit (Gewinner) | 0,76 [0,56; 0,94] | 88 % | 0,91 | 0,87 | 0,50 | 121 |
| TF-IDF + log. Regression | 0,58 [0,53; 0,61] | 86 % | 0,89 | 0,84 | 0,00 | 121 |
| Zero-Shot (DeBERTa-v3-large) | 0,51 [0,22; 0,59] | 44 % | 0,08 | 0,58 | 0,86 | 121 |

*Referenz: Konsens der beiden Modelle; Kriterium Macro-F1 ≥ 0,70. Jeder Kandidat einmal auf der Testmenge ausgewertet (Sperrdatei). Nur 3 S-Testfragen, daher breites Intervall.*
