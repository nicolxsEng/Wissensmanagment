**T12** Klassifikator der neuen TF2-Messung (D39): Kandidaten, Kreuzvalidierung und Prüfmenge

| Verfahren | Macro-F1 Kreuzvalidierung | Macro-F1 Prüfmenge | Übereinstimmung | F1 G / U / S |
|---|---|---|---|---|
| TF-IDF + log. Regression | 0,66 [0,62; 0,69] | 0,73 [0,68; 0,78] | 83 % | 0,87 / 0,77 / 0,55 |
| SetFit (mpnet) (gewählt) | 0,74 [0,71; 0,77] | 0,77 [0,72; 0,81] | 85 % | 0,89 / 0,79 / 0,63 |
| DeBERTa-v3-base (weiche Labels) | 0,74 [0,71; 0,76] | 0,75 [0,71; 0,79] | 84 % | 0,88 / 0,80 / 0,58 |

*Auswahl nur per 5-facher Kreuzvalidierung auf dem Pool (2.832 Fragen mit Mehrheit); bei Abstand < 0,01 das einfachere Verfahren. Jeder Kandidat genau einmal auf der Prüfmenge; der Gewinner stand vorher fest. Kriterium Macro-F1 ≥ 0,70 (b): erfüllt. Übereinstimmung = gleiches Label wie die Panel-Mehrheit.*
