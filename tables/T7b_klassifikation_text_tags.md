**T7b** Einordnung je Frage aus Text + Tags (D35): Vergleich der Verfahren

| Verfahren | Eingabe | Macro-F1 [95-%-KI] | Genauigkeit | F1 G | F1 U | F1 S | Testfragen |
|---|---|---|---|---|---|---|---|
| SetFit (Gewinner) | nur Text | 0,60 [0,56; 0,63] | 89 % | 0,92 | 0,87 | 0,00 | 123 |
| SetFit | Text + Tags | 0,60 [0,55; 0,63] | 89 % | 0,93 | 0,87 | 0,00 | 123 |
| TF-IDF + log. Regression | Text + Tags | 0,55 [0,50; 0,59] | 83 % | 0,87 | 0,76 | 0,00 | 123 |
| Tag-Regel (nur Tag-Gruppen) | nur Tags | 0,40 [0,33; 0,46] | 71 % | 0,81 | 0,38 | 0,00 | 123 |

*Referenz: Konsens von Qwen3.5-9B und Phi-4 mit Tags (κ = 0,59, 477 Fragen); Prüfung durch Ministral 3: κ = 0,90 (bestätigt). Eigene gesperrte Testmenge, jeder Kandidat einmal. „nur Text“ = gleiche neue Referenz, aber ohne Tags in der Eingabe. Macro-F1 ≥ 0,70 nötig für die Hauptmessung (D35); unter den 3 S-Testfragen traf kein Verfahren eine. Die Variante aus AP10 (T7) bleibt bestehen.*
