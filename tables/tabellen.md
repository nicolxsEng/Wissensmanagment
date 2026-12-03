# Tabellen (AP13)

Erzeugt mit `scripts/13_tables.py`. Je Tabelle liegen in `tables/` CSV (ungerundet), Markdown und LaTeX (booktabs).

**T0** Datengrundlage je Oktober 2008–2026 (Fallzahlen)

| Jahr | Fragen | davon neue Typen | Score ≥ 1 | Antworten | im 7-Tage-Fenster | nur G-Tag | nur U-Tag | G und U | keine Gruppe | LLM-kodiert | klassifiziert | Themen-Titel |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2008 | 14.572 | 0 | 13.148 | 79.263 | 48.878 | 4.938 | 445 | 90 | 9.099 | 0 | 0 | 0 |
| 2009 | 36.316 | 0 | 25.309 | 110.779 | 81.333 | 13.651 | 840 | 149 | 21.676 | 0 | 0 | 0 |
| 2010 | 63.754 | 0 | 43.854 | 153.513 | 114.187 | 23.397 | 1.434 | 295 | 38.628 | 0 | 0 | 0 |
| 2011 | 101.000 | 0 | 64.449 | 207.663 | 160.876 | 37.414 | 2.811 | 508 | 60.267 | 0 | 0 | 0 |
| 2012 | 149.906 | 0 | 91.612 | 274.912 | 219.787 | 56.343 | 4.459 | 819 | 88.285 | 0 | 0 | 0 |
| 2013 | 183.847 | 0 | 92.712 | 314.076 | 252.591 | 76.444 | 4.754 | 1.118 | 101.531 | 0 | 0 | 0 |
| 2014 | 172.630 | 0 | 78.743 | 256.761 | 208.229 | 69.900 | 5.728 | 1.009 | 95.993 | 0 | 0 | 0 |
| 2015 | 186.030 | 0 | 93.697 | 263.796 | 218.595 | 75.466 | 6.841 | 1.313 | 102.410 | 50 | 2.000 | 882 |
| 2016 | 175.227 | 0 | 82.799 | 238.845 | 197.479 | 75.279 | 7.117 | 1.459 | 91.372 | 50 | 2.000 | 882 |
| 2017 | 169.633 | 0 | 77.522 | 225.214 | 186.476 | 77.131 | 7.206 | 1.451 | 83.845 | 50 | 2.000 | 882 |
| 2018 | 160.371 | 0 | 73.712 | 208.828 | 175.269 | 72.216 | 7.813 | 1.465 | 78.877 | 50 | 2.000 | 882 |
| 2019 | 152.587 | 0 | 66.871 | 192.077 | 161.959 | 71.789 | 7.593 | 1.734 | 71.471 | 50 | 2.000 | 882 |
| 2020 | 141.748 | 0 | 59.548 | 168.276 | 144.074 | 71.385 | 7.351 | 1.897 | 61.115 | 50 | 2.000 | 882 |
| 2021 | 118.763 | 0 | 47.570 | 135.790 | 116.536 | 60.155 | 6.358 | 1.718 | 50.532 | 50 | 2.000 | 882 |
| 2022 | 105.739 | 0 | 37.034 | 114.622 | 100.313 | 54.426 | 5.480 | 1.630 | 44.203 | 50 | 2.000 | 882 |
| 2023 | 52.333 | 0 | 18.334 | 52.274 | 44.401 | 23.992 | 3.232 | 960 | 24.149 | 50 | 2.000 | 882 |
| 2024 | 23.161 | 0 | 8.888 | 23.309 | 20.167 | 9.821 | 1.535 | 461 | 11.344 | 50 | 2.000 | 882 |
| 2025 | 5.262 | 41 | 2.499 | 4.769 | 4.163 | 1.981 | 319 | 87 | 2.834 | 50 | 2.000 | 882 |
| 2026 | 949 | 67 | 377 | 1.015 | 954 | 300 | 39 | 10 | 533 | 50 | 829 | 882 |

*Vollerhebung über die Stack Exchange API (Download 11.–14.11.2026). Gruppenspalten: klassische Fragen nach Tags der Hauptauswertung (G 155, U 14 Tags; „G und U“ zählt in beiden Gruppen). Stichproben: LLM-kodiert = Referenzfragen (50 je Jahr 2015–2026), klassifiziert = 2.000 je Jahr (2026 alle klassischen ohne die LLM-kodierten), Themen = 882 Titel je Jahr. Gelöschte Fragen und Antworten sind nicht enthalten.*


**T1** Kennzahlen K1–K9 je Oktober 2008–2026

| Jahr | K1 Fragen | neue Typen | K2 Antw./Frage | K3 unbeantw. | K4 Std. | K5 in 24 h | K6 akzept. | K8 Zeichen | K9 KI-Tag |
|---|---|---|---|---|---|---|---|---|---|
| 2008 | 14.572 | 0 | 3,35 | 3,8 % | 0,1 | 93,3 % | 67,5 % | 422 | 0,0 % |
| 2009 | 36.316 | 0 | 2,24 | 6,1 % | 0,2 | 89,6 % | 66,9 % | 408 | 0,0 % |
| 2010 | 63.754 | 0 | 1,79 | 9,7 % | 0,2 | 85,6 % | 64,7 % | 399 | 0,0 % |
| 2011 | 101.000 | 0 | 1,59 | 11,1 % | 0,3 | 83,6 % | 64,6 % | 416 | 0,0 % |
| 2012 | 149.906 | 0 | 1,47 | 13,8 % | 0,3 | 80,5 % | 58,8 % | 427 | 0,0 % |
| 2013 | 183.847 | 0 | 1,37 | 15,6 % | 0,3 | 78,7 % | 52,6 % | 418 | 0,0 % |
| 2014 | 172.630 | 0 | 1,21 | 19,1 % | 0,4 | 74,5 % | 50,2 % | 426 | 0,0 % |
| 2015 | 186.030 | 0 | 1,18 | 20,6 % | 0,5 | 72,8 % | 46,9 % | 418 | 0,0 % |
| 2016 | 175.227 | 0 | 1,13 | 22,4 % | 0,5 | 70,8 % | 44,8 % | 418 | 0,0 % |
| 2017 | 169.633 | 0 | 1,10 | 22,9 % | 0,6 | 70,1 % | 44,1 % | 422 | 0,0 % |
| 2018 | 160.371 | 0 | 1,09 | 23,6 % | 0,6 | 69,5 % | 43,6 % | 425 | 0,0 % |
| 2019 | 152.587 | 0 | 1,06 | 24,4 % | 0,7 | 68,2 % | 42,3 % | 438 | 0,0 % |
| 2020 | 141.748 | 0 | 1,02 | 24,5 % | 0,7 | 67,9 % | 43,3 % | 427 | 0,0 % |
| 2021 | 118.763 | 0 | 0,98 | 26,3 % | 0,8 | 65,9 % | 40,4 % | 422 | 0,1 % |
| 2022 | 105.739 | 0 | 0,95 | 27,5 % | 0,9 | 64,4 % | 38,0 % | 426 | 0,1 % |
| 2023 | 52.333 | 0 | 0,85 | 32,0 % | 1,8 | 57,8 % | 33,6 % | 511 | 0,6 % |
| 2024 | 23.161 | 0 | 0,87 | 32,0 % | 2,6 | 55,8 % | 33,0 % | 589 | 0,7 % |
| 2025 | 5.262 | 41 | 0,77 | 41,8 % | 2,9 | 47,2 % | 28,8 % | 658 | 1,7 % |
| 2026 | 949 | 67 | 0,98 | 31,6 % | 1,7 | 59,3 % | 30,0 % | 706 | 1,8 % |

*K1: alle Fragen, davon neue Fragetypen; K2–K9: klassische Fragen, Antworten nur im 7-Tage-Fenster (plan.md 5.2). K2 Antworten je Frage (Mittel), K3 ohne Antwort, K4 Stunden bis zur ersten Antwort (Median der beantworteten), K5 Antwort innerhalb 24 h, K6 akzeptierte Antwort, K8 Zeichen ohne Code (Median), K9 mit KI-Tag. 2025/2026 nur Bestätigung (kleine Fallzahlen).*


**T2** Veränderung 2022 → 2024/2025/2026 (klassische Fragen)

| Kennzahl | 2022 | 2024 | Δ 2024 | h 2024 | 2025 | Δ 2025 | h 2025 | 2026 | Δ 2026 | h 2026 |
|---|---|---|---|---|---|---|---|---|---|---|
| K1 Fragen | 105.739 | 23.161 | −78,1 % | – | 5.221 | −95,1 % | – | 882 | −99,2 % | – |
| K2 Antworten je Frage (Mittel) | 0,95 | 0,87 | −8,2 % | – | 0,77 | −18,4 % | – | 0,98 | +3,6 % | – |
| K3 Unbeantwortet | 27,5 % | 32,0 % | +16,7 % | +0,10 | 41,8 % | +52,2 % | +0,30 | 31,6 % | +15,2 % | +0,09 |
| K4 Std. bis zur ersten Antwort (Median) | 0,9 | 2,6 | +192,3 % | – | 2,9 | +229,0 % | – | 1,7 | +97,4 % | – |
| K5 Antwort in 24 h | 64,4 % | 55,8 % | −13,3 % | −0,18 | 47,2 % | −26,7 % | −0,35 | 59,3 % | −7,9 % | −0,11 |
| K6 Akzeptierte Antwort | 38,0 % | 33,0 % | −13,2 % | −0,11 | 28,8 % | −24,3 % | −0,20 | 30,0 % | −21,0 % | −0,17 |
| K8 Textlänge ohne Code (Median) | 426 | 589 | +38,3 % | – | 658 | +54,5 % | – | 706 | +65,7 % | – |
| K9 Mit KI-Tag | 0,1 % | 0,7 % | +829,8 % | +0,11 | 1,7 % | +2.073,5 % | +0,20 | 1,8 % | +2.239,2 % | +0,21 |

*Δ = Veränderung in %; h = Cohens h (nur Anteile). 2025/2026 nur Bestätigung.*


**T3** Unterbrochene Zeitreihe: Abweichung vom Trend 2015–2022 und segmentierte Regression

| Kennzahl | Skala | Abweichung 2023 | Abweichung 2024 | Niveau 2023 (β2) | Steigung (β3) |
|---|---|---|---|---|---|
| K1 Fragen | log | −50,2 % ▼ | −76,2 % ▼ | 0,65 [0,40; 1,04] | 0,27 [0,22; 0,33] |
| K2 Antworten je Frage (Mittel) | log | −8,7 % ▼ | −3,6 % | 0,89 [0,77; 1,03] | 1,06 [1,00; 1,13] |
| K3 Unbeantwortet | logit | +13,7 % ▲ | +10,1 % ▲ | 1,26 [0,89; 1,77] | 0,99 [0,86; 1,14] |
| K4 Std. bis zur ersten Antwort (Median) | log | +93,6 % ▲ | +151,0 % ▲ | 2,35 [1,56; 3,55] | 0,92 [0,77; 1,09] |
| K5 Antwort in 24 h | logit | −9,3 % ▼ | −10,7 % ▼ | 0,72 [0,50; 1,02] | 1,04 [0,89; 1,20] |
| K6 Akzeptierte Antwort | logit | −12,2 % ▼ | −11,5 % ▼ | 0,82 [0,71; 0,94] | 0,97 [0,92; 1,03] |
| K8 Textlänge ohne Code (Median) | log | +18,8 % ▲ | +36,5 % ▲ | 1,21 [1,15; 1,27] | 1,11 [1,09; 1,13] |

*Abweichung = beobachtet / fortgeschrieben − 1; ▼/▲ außerhalb des 95-%-Vorhersageintervalls. β2, β3 als Faktor (Log-Skala) bzw. Odds Ratio (Logit-Skala) mit 95-%-KI; nur 12 Punkte, Autokorrelation nicht modelliert, daher beschreibend.*


**T4** Übereinstimmung der Einordnungen (Cohens κ)

| Vergleich | n | κ [95-%-KI] | Übereinstimmung | κ ≥ 0,61 |
|---|---|---|---|---|
| Tags Runde 1 (Prompt v1): qwen3.5:9b ↔ phi4:14b | 269 | 0,37 [0,28; 0,45] | 58 % | nicht erfüllt |
| Tags Runde 2 (Hauptauswertung): qwen3.5:9b ↔ phi4:14b | 269 | 0,22 [0,11; 0,33] | 66 % | nicht erfüllt |
| Fragen (600): qwen3.5:9b ↔ phi4:14b | 599 | 0,55 [0,49; 0,61] | 76 % | nicht erfüllt |
| Prüfung Tags (40, D29/D30): ministral-3:14b ↔ Konsens | 40 | 0,85 [0,67; 1,00] | 92 % | erfüllt |
| Prüfung Fragen (100, D29/D30): ministral-3:14b ↔ Konsens | 100 | 0,82 [0,70; 0,93] | 91 % | erfüllt |

*Alle Einordnungen durch lokale Sprachmodelle; keine menschliche Prüfung (D30). Prüfung: Kriterien vorab festgelegt (D29), Tags zusätzlich je Gruppe ≥ 80 % gleich (G 88 %, U 100 %). Bootstrap-KI mit 2.000 Ziehungen.*

**T4a** Kreuztabelle Tags, Runde 2: Zeilen qwen3.5:9b, Spalten phi4:14b

| Qwen \ Phi-4 | G | U | K |
|---|---|---|---|
| G | 155 | 26 | 40 |
| U | 0 | 14 | 4 |
| K | 20 | 1 | 9 |

*G = Grundlagen, U = Umgebung, K = keine eindeutige Zuordnung, S = Sonstige.*

**T4b** Kreuztabelle Fragen (600): Zeilen qwen3.5:9b, Spalten phi4:14b

| Qwen \ Phi-4 | G | U | S |
|---|---|---|---|
| G | 272 | 64 | 8 |
| U | 51 | 168 | 0 |
| S | 12 | 8 | 16 |

*G = Grundlagen, U = Umgebung, K = keine eindeutige Zuordnung, S = Sonstige.*


**T5** Gruppen der Hauptauswertung (Tags, die beide Modelle gleich einordneten)

| Gruppe | Tags | Liste |
|---|---|---|
| Umgebung | 14 | .net-6.0, amazon-web-services, android-studio, azure, docker, docker-compose, google-cloud-platform, heroku, jenkins, macos, pip, ubuntu, windows, xcode |
| Grundlagen | 155 | airflow, ajax, algorithm, android-jetpack-compose, angular, apache-spark, apache-spark-sql, arrays, asp.net-core, asp.net-mvc, assembly, async-await, asynchronous, axios, bash, beautifulsoup, blazor, bootstrap-5, button, class, css, csv, curl, cypress, data-structures, dataframe, date, datetime, deep-learning, dictionary, discord, discord.js, discord.py, django, django-models, django-rest-framework, django-views, dplyr, email, entity-framework-core, error-handling, excel, excel-formula, exception, expo, express, fastapi, file, filter, firebase-authentication, flask, flutter, for-loop, forms, frontend, function, generics, ggplot2, gitlab, google-apps-script, google-sheets-formula, graph, graphql, group-by, hibernate, html, http, if-statement, image, indexing, input, jestjs, join, jpa, jquery, json, jwt, keras, lambda, linq, list, logging, loops, machine-learning, material-ui, matplotlib, matrix, maui, mongoose, multithreading, nestjs, network-programming, next.js, numpy, nuxt.js, object, oop, opencv, optimization, pandas, parsing, plot, plotly, pointers, pyspark, python-requests, pytorch, qt, random, react-hooks, react-native, react-redux, react-router, reactjs, recursion, redux, regex, rest, ruby-on-rails, rxjs, scikit-learn, selenium-webdriver, shell, shiny, sockets, sorting, split, spring-data-jpa, sql, sqlalchemy, sqlite, string, svg, swiftui, t-sql, tailwind-css, tensorflow, testing, tkinter, unit-testing, unity-game-engine, user-interface, validation, variables, vba, vite, vuejs2, vuejs3, web-scraping, websocket, while-loop, winforms, xaml, xpath, yaml |

*Runde 2 (Prompt v3, D25/D26); Synonyme zusammengeführt (D15).*


**T6** Gruppenvergleich: Fragen je Gruppe 2022 und 2024, Veränderung und Gegenproben

| Variante | Tags G/U | Fragen G 2022→2024 | Δ G | Fragen U 2022→2024 | Δ U | Anteil U | Δ U − Δ G (p) | Weglassen | Placebo 2019→2021 (p) |
|---|---|---|---|---|---|---|---|---|---|
| Runde 2 (Hauptauswertung) | 155/14 | 56.056 → 10.282 | −81,7 % | 7.110 → 1.996 | −71,9 % | 6,7 % → 8,6 % | +9,7 Pp. (0,004) | +6,0 bis +11,7 | +2,4 (0,51) |
| Runde 1 | 63/28 | 29.264 → 4.049 | −86,2 % | 10.221 → 2.747 | −73,1 % | 9,7 % → 11,9 % | +13,0 Pp. (0,000) | +12,5 bis +13,6 | −7,1 (0,80) |
| Kern beider Runden | 59/12 | 28.365 → 3.891 | −86,3 % | 4.792 → 1.236 | −74,2 % | 4,5 % → 5,3 % | +12,1 Pp. (0,002) | +10,9 bis +13,5 | −1,0 (0,57) |
| von der Prüfinstanz bestätigt | 147/14 | 55.329 → 10.118 | −81,7 % | 7.110 → 1.996 | −71,9 % | 6,7 % → 8,6 % | +9,8 Pp. (0,003) | +6,0 bis +11,8 | +2,5 (0,50) |

*Tag-Weg (AP07), seit D39 Gegenprobe; Hauptmessung siehe T13. Klassische Fragen; eine Frage zählt zu jeder Gruppe, von der sie einen Tag trägt. Δ U − Δ G: um wie viele Prozentpunkte Umgebungsfragen weniger stark zurückgehen; p aus dem Permutationstest mit 10.000 Zufallsgruppen gleicher Größe aus den 269 Kandidaten-Tags (einseitig). Weglassen: Spanne ohne jeweils einen Tag. Placebo: dieselbe Rechnung für 2019 → 2021 vor ChatGPT.*


**T7** Vergleich der Klassifikationsverfahren auf der gesperrten Testmenge

| Verfahren | Macro-F1 [95-%-KI] | Genauigkeit | F1 G | F1 U | F1 S | Testfragen |
|---|---|---|---|---|---|---|
| SetFit (Gewinner) | 0,76 [0,56; 0,94] | 88 % | 0,91 | 0,87 | 0,50 | 121 |
| TF-IDF + log. Regression | 0,58 [0,53; 0,61] | 86 % | 0,89 | 0,84 | 0,00 | 121 |
| Zero-Shot (DeBERTa-v3-large) | 0,51 [0,22; 0,59] | 44 % | 0,08 | 0,58 | 0,86 | 121 |

*Referenz: Konsens der beiden Modelle; Kriterium Macro-F1 ≥ 0,70. Jeder Kandidat einmal auf der Testmenge ausgewertet (Sperrdatei). Nur 3 S-Testfragen, daher breites Intervall.*


**T7b** Einordnung je Frage aus Text + Tags (D35): Vergleich der Verfahren

| Verfahren | Eingabe | Macro-F1 [95-%-KI] | Genauigkeit | F1 G | F1 U | F1 S | Testfragen |
|---|---|---|---|---|---|---|---|
| SetFit (Gewinner) | nur Text | 0,60 [0,56; 0,63] | 89 % | 0,92 | 0,87 | 0,00 | 123 |
| SetFit | Text + Tags | 0,60 [0,55; 0,63] | 89 % | 0,93 | 0,87 | 0,00 | 123 |
| TF-IDF + log. Regression | Text + Tags | 0,55 [0,50; 0,59] | 83 % | 0,87 | 0,76 | 0,00 | 123 |
| Tag-Regel (nur Tag-Gruppen) | nur Tags | 0,40 [0,33; 0,46] | 71 % | 0,81 | 0,38 | 0,00 | 123 |

*Referenz: Konsens von Qwen3.5-9B und Phi-4 mit Tags (κ = 0,59, 477 Fragen); Prüfung durch Ministral 3: κ = 0,90 (bestätigt). Eigene gesperrte Testmenge, jeder Kandidat einmal. „nur Text“ = gleiche neue Referenz, aber ohne Tags in der Eingabe. Macro-F1 ≥ 0,70 nötig für die Hauptmessung (D35); unter den 3 S-Testfragen traf kein Verfahren eine. Die Variante aus AP10 (T7) bleibt bestehen.*


**T7c** Alle klassischen Fragen 2015–2026 nach Kategorie aus dem Fragetext (gezählt)

| Jahr | Fragen | G AP10 | U AP10 | S AP10 | G D35 | U D35 | S D35 | G D39 | U D39 | S D39 |
|---|---|---|---|---|---|---|---|---|---|---|
| 2015 | 186.030 | 126.537 (68,0 %) | 55.224 (29,7 %) | 4.269 (2,3 %) | 134.789 (72,5 %) | 48.454 (26,0 %) | 2.787 (1,5 %) | 129.052 (69,4 %) | 48.902 (26,3 %) | 8.076 (4,3 %) |
| 2016 | 175.227 | 117.902 (67,3 %) | 53.676 (30,6 %) | 3.649 (2,1 %) | 126.213 (72,0 %) | 46.734 (26,7 %) | 2.280 (1,3 %) | 121.263 (69,2 %) | 46.884 (26,8 %) | 7.080 (4,0 %) |
| 2017 | 169.633 | 113.668 (67,0 %) | 52.563 (31,0 %) | 3.402 (2,0 %) | 121.818 (71,8 %) | 45.740 (27,0 %) | 2.075 (1,2 %) | 117.434 (69,2 %) | 45.763 (27,0 %) | 6.436 (3,8 %) |
| 2018 | 160.371 | 107.037 (66,7 %) | 50.377 (31,4 %) | 2.957 (1,8 %) | 114.703 (71,5 %) | 43.860 (27,3 %) | 1.808 (1,1 %) | 110.941 (69,2 %) | 43.602 (27,2 %) | 5.828 (3,6 %) |
| 2019 | 152.587 | 102.422 (67,1 %) | 47.499 (31,1 %) | 2.666 (1,7 %) | 109.665 (71,9 %) | 41.304 (27,1 %) | 1.618 (1,1 %) | 105.994 (69,5 %) | 41.374 (27,1 %) | 5.219 (3,4 %) |
| 2020 | 141.748 | 96.979 (68,4 %) | 42.909 (30,3 %) | 1.860 (1,3 %) | 103.393 (72,9 %) | 37.292 (26,3 %) | 1.063 (0,7 %) | 100.226 (70,7 %) | 37.735 (26,6 %) | 3.787 (2,7 %) |
| 2021 | 118.763 | 80.542 (67,8 %) | 36.615 (30,8 %) | 1.606 (1,4 %) | 85.955 (72,4 %) | 31.934 (26,9 %) | 874 (0,7 %) | 83.282 (70,1 %) | 32.220 (27,1 %) | 3.261 (2,7 %) |
| 2022 | 105.739 | 71.901 (68,0 %) | 32.538 (30,8 %) | 1.300 (1,2 %) | 76.483 (72,3 %) | 28.546 (27,0 %) | 710 (0,7 %) | 74.389 (70,4 %) | 28.607 (27,1 %) | 2.743 (2,6 %) |
| 2023 | 52.333 | 29.761 (56,9 %) | 21.947 (41,9 %) | 625 (1,2 %) | 32.789 (62,7 %) | 19.207 (36,7 %) | 337 (0,6 %) | 31.782 (60,7 %) | 19.271 (36,8 %) | 1.280 (2,4 %) |
| 2024 | 23.161 | 12.169 (52,5 %) | 10.716 (46,3 %) | 276 (1,2 %) | 13.619 (58,8 %) | 9.424 (40,7 %) | 118 (0,5 %) | 13.136 (56,7 %) | 9.541 (41,2 %) | 484 (2,1 %) |
| 2025 | 5.221 | 2.291 (43,9 %) | 2.896 (55,5 %) | 34 (0,7 %) | 2.685 (51,4 %) | 2.519 (48,2 %) | 17 (0,3 %) | 2.577 (49,4 %) | 2.553 (48,9 %) | 91 (1,7 %) |
| 2026 | 882 | 428 (48,5 %) | 440 (49,9 %) | 14 (1,6 %) | 475 (53,9 %) | 400 (45,4 %) | 7 (0,8 %) | 451 (51,1 %) | 400 (45,4 %) | 31 (3,5 %) |

*Alle drei Text-Klassifikatoren auf jede Frage angewendet. D39 = neue Messung aus Text + Tags (Hauptmessung; korrigierte Werte mit Intervall in T13); AP10 und D35 sind Gegenproben. G = Grundlagen, U = Umgebung, S = Sonstige; Werte gezählt, nicht hochgerechnet, ohne Korrektur. Der Fehler des Klassifikators (T7, T7b) bleibt. Neu trainierte Modelle geben auf den 22.829 Stichprobenfragen 98,2 % (AP10) bzw. 98,9 % (D35) dieselben Labels wie im Stichprobenlauf.*


**T8** Themen der Fragetitel (BERTopic), sortiert nach Veränderung des Anteils

| Code | Name (Sprachmodell) | Beispiel (Frage-ID) | 2015–2022 | 2023–2026 | Δ Pp. | Prüfung A/B | bestätigt |
|---|---|---|---|---|---|---|---|
| T05 | C++ compilation and linking errors | C++/SDL "initial value of reference to a non… (52779227) | 4,5 % | 8,5 % | +4,0 | 0/4 | nein |
| T15 | Asynchronous concurrency patterns | How should I persist frequently updated in-m… (80010134) | 3,0 % | 5,5 % | +2,5 | 1/3 | nein |
| T20 | Real-time messaging and reconnection | Listen to mqtt messages for x minutes (64462761) | 2,1 % | 3,3 % | +1,2 | 1/1 | nein |
| T14 | Android Studio build errors | Intellij Idea error while importing projet f… (58461940) | 3,6 % | 4,8 % | +1,1 | 1/1 | nein |
| T02 | Azure DevOps CI/CD pipelines | CI / CD Salesforce - Bitbucket ENVIRONMENT v… (79059230) | 5,8 % | 6,9 % | +1,1 | 1/2 | nein |
| T03 | Python import and attribute errors | Python NameError: (52618663) | 5,4 % | 6,3 % | +0,9 | 0/0 | nein |
| T10 | OAuth2 API authentication | Requests keeps returning 403 status, even wh… (69758799) | 4,9 % | 5,6 % | +0,7 | 1/1 | nein |
| T23 | Unicode encoding and text display | How to display badly decoded Unicode charact… (58637813) | 1,3 % | 2,0 % | +0,6 | 2/2 | nein |
| T21 | Plot customization and formatting | Add more deciamals to matplotlib chart? (58579265) | 1,9 % | 2,4 % | +0,5 | 5/8 | nein |
| T29 | Angle and coordinate calculation | how can I find the x, y from a rotated degree (73922517) | 0,7 % | 0,9 % | +0,2 | 6/5 | nein |
| T26 | Enum identifiers and hashing | How to avoid duplicate enum value from other… (40125873) | 0,4 % | 0,6 % | +0,2 | 0/0 | nein |
| T22 | File upload implementation | How to upload picture into a database with a… (40343671) | 2,3 % | 2,5 % | +0,1 | 2/3 | nein |
| T06 | iOS app development | Failed to build iOS app Error output from Xc… (73991801) | 5,6 % | 5,7 % | +0,1 | 5/3 | nein |
| T08 | CSS layout and positioning | An element with position set to fixed in CSS… (79052599) | 5,0 % | 5,1 % | +0,1 | 7/5 | nein |
| T27 | Java logging configuration | Is the configuration in the log4j2.xml file … (69481664) | 0,6 % | 0,6 % | +0,1 | 1/1 | nein |
| T17 | TypeScript and Java generics | Preserve type when getting nested property v… (77213436) | 2,9 % | 2,9 % | −0,1 | 0/0 | nein |
| T28 | WooCommerce product data retrieval | How to get products name insade all arrray? (74123320) | 0,7 % | 0,6 % | −0,1 | 0/1 | nein |
| T30 | Email sending with SMTP | Send email with Visual Studio 2010 c# and ex… (64388638) | 0,5 % | 0,4 % | −0,1 | 1/2 | nein |
| T11 | Hibernate database exceptions | hibernate doesn't build query correctly (52905759) | 4,6 % | 4,5 % | −0,1 | 0/0 | nein |
| T18 | Date and time formatting | Wrong date and time showed (73954195) | 2,2 % | 2,0 % | −0,2 | 2/4 | nein |
| T24 | Ruby on Rails development | Ruby on rails: Model Form (46945156) | 1,1 % | 0,7 % | −0,4 | 9/9 | ja |
| T25 | URL path manipulation | How to remove Page URL from routing path in … (64272633) | 1,6 % | 1,1 % | −0,5 | 3/3 | nein |
| T12 | MongoDB aggregation queries | Distinct values with geoQuery works in Mongo… (46761652) | 3,1 % | 2,5 % | −0,6 | 2/1 | nein |
| T19 | Laravel framework errors | Laravel 5 variable not being recognised (40202298) | 2,5 % | 1,8 % | −0,7 | 3/2 | nein |
| T16 | Button click event handling | How do I get the next button to be disabled … (74017056) | 4,0 % | 3,1 % | −0,9 | 0/1 | nein |
| T07 | String pattern extraction and replacement | Split and capture text ending with brackets … (80011025) | 5,4 % | 4,0 % | −1,4 | 1/1 | nein |
| T01 | React component and state issues | ReactJS error when passing a function as a p… (64218295) | 6,8 % | 5,3 % | −1,5 | 2/2 | nein |
| T13 | JSON parsing and manipulation | Error while parsing JSON string using JQuery (33156225) | 3,4 % | 1,7 % | −1,6 | 0/1 | nein |
| T09 | Pandas DataFrame column manipulation | How can I group by two columns interchangeab… (64605551) | 6,2 % | 4,1 % | −2,1 | 0/2 | nein |
| T04 | Array iteration and indexing | Properly iterating values inside of a for lo… (74181089) | 8,1 % | 4,6 % | −3,4 | 4/3 | nein |

*Je Jahr 882 Titel 2015–2026. Prüfung: passende Titel von 10 zufälligen je Modell (A = Qwen3.5-9B, B = Phi-4); bestätigt, wenn beide ≥ 8. Nur 1 von 30 bestätigt → nur als Hinweis (D28). Link: https://stackoverflow.com/q/<ID>.*


**T9** Neue Fragetypen (advice, best-practices) ab Oktober 2025 und klassische Fragen

| Jahr | Typ | Fragen | Score 0 | Antworten je Frage | unbeantwortet | akzeptiert | geschlossen | Textlänge |
|---|---|---|---|---|---|---|---|---|
| 2025 | advice | 23 | 74 % | 2,43 | 30 % | 0 % | 4 % | 603 |
| 2025 | best-practices | 18 | 89 % | 3,61 | 0 % | 6 % | 0 % | 624 |
| 2025 | klassisch | 5.221 | 45 % | 0,77 | 42 % | 29 % | 7 % | 658 |
| 2026 | advice | 32 | 12 % | 0,97 | 50 % | 19 % | 34 % | 876 |
| 2026 | best-practices | 35 | 17 % | 1,60 | 26 % | 43 % | 23 % | 968 |
| 2026 | klassisch | 882 | 17 % | 0,98 | 32 % | 30 % | 27 % | 706 |

*Antworten im 7-Tage-Fenster; Score und Schließung heutige Werte. Kleine Fallzahlen.*


**T10** Antwortende (Antworten im 7-Tage-Fenster auf klassische Fragen)

| Kennzahl | 2015 | 2022 | 2024 | 2026 | Δ 2022→2024 |
|---|---|---|---|---|---|
| Antwortende (Konten mit ≥ 1 Antwort) | 54.685 | 30.538 | 8.623 | 468 | −71,8 % |
| Antwortende je 100 Fragen | 29,4 | 28,9 | 37,2 | 53,1 | +28,9 % |
| Antwortende auf Grundlagenfragen | 30.338 | 19.137 | 4.626 | 237 | −75,8 % |
| Antwortende auf Umgebungsfragen | 4.648 | 3.062 | 924 | 29 | −69,8 % |

*Konten, nicht Personen; Antworten ohne Konto nicht gezählt (D17). Je Oktober gezählt, keine Verfolgung einzelner Konten über Jahre (D34). Gruppen: Hauptauswertung. 2026 nur Bestätigung.*


**T11** Panel der neuen TF2-Messung (D39): Verteilung, Grenzfälle, Übereinstimmung, Prüfung

| Kennzahl | alle | 2015–2022 | 2023–2024 | 2025–2026 |
|---|---|---|---|---|
| Fragen | 4.250 | 2.800 | 775 | 675 |
| Mehrheit G / U / S | 63 % / 33 % / 4 % | 69 % / 27 % / 4 % | 56 % / 41 % / 3 % | 49 % / 48 % / 3 % |
| Grenzfälle (2:1) | 26,0 % | 24,2 % | 29,4 % | 29,3 % |
| ohne Mehrheit | 25 | 15 | 3 | 7 |
| Fleiss-κ | 0,64 | 0,64 | 0,62 | 0,61 |
| Krippendorffs α | 0,64 | 0,64 | 0,62 | 0,61 |
| Gwets AC1 | 0,76 | 0,78 | 0,73 | 0,72 |
| κ Gemma 4 ↔ Mehrheit (Prüfmenge) | 0,69 [0,65; 0,72] | 0,69 [0,64; 0,73] | 0,69 [0,61; 0,76] | 0,65 [0,55; 0,75] |

*Pool 2.850 und Prüfmenge 1.400 Fragen, eingeordnet von drei lokalen Sprachmodellen mit dem unveränderten Prompt aus Titel, Tags, Text und Code-Auszug; Referenz = Mehrheit. Je Modell G / U / S: Qwen3.5-9B 63 % / 34 % / 3 %; Phi-4 14B 61 % / 35 % / 4 %; Ministral 3 14B 65 % / 30 % / 5 %. Prüfung der Referenz durch ein viertes Modell eines weiteren Entwicklers (Gemma 4 12B) auf der Prüfmenge, Kriterium κ ≥ 0,61 (D40); nur einstimmige Fragen κ = 0,82 [0,79; 0,86], nur Grenzfälle κ = 0,34 [0,26; 0,42]. Keine Person hat die Einordnungen geprüft.*


**T12** Klassifikator der neuen TF2-Messung (D39): Kandidaten, Kreuzvalidierung und Prüfmenge

| Verfahren | Macro-F1 Kreuzvalidierung | Macro-F1 Prüfmenge | Übereinstimmung | F1 G / U / S |
|---|---|---|---|---|
| TF-IDF + log. Regression | 0,66 [0,62; 0,69] | 0,73 [0,68; 0,78] | 83 % | 0,87 / 0,77 / 0,55 |
| SetFit (mpnet) (gewählt) | 0,74 [0,71; 0,77] | 0,77 [0,72; 0,81] | 85 % | 0,89 / 0,79 / 0,63 |
| DeBERTa-v3-base (weiche Labels) | 0,74 [0,71; 0,76] | 0,75 [0,71; 0,79] | 84 % | 0,88 / 0,80 / 0,58 |

*Auswahl nur per 5-facher Kreuzvalidierung auf dem Pool (2.832 Fragen mit Mehrheit); bei Abstand < 0,01 das einfachere Verfahren. Jeder Kandidat genau einmal auf der Prüfmenge; der Gewinner stand vorher fest. Kriterium Macro-F1 ≥ 0,70 (b): erfüllt. Übereinstimmung = gleiches Label wie die Panel-Mehrheit.*


**T12b** Abweichung des gewählten Klassifikators (SetFit (mpnet)) von der Panel-Mehrheit auf der Prüfmenge

| Prüffragen | Fragen | Abweichung [95-%-KI] |
|---|---|---|
| alle Prüffragen | 1.393 | 14,9 % [13,2 %; 16,9 %] |
| 2015–2022 | 896 | 12,4 % [10,4 %; 14,7 %] |
| 2023–2024 | 298 | 19,8 % [15,7 %; 24,7 %] |
| 2025–2026 | 199 | 19,1 % [14,2 %; 25,1 %] |
| einstimmig (3:0) | 1.033 | 7,3 % [5,8 %; 9,0 %] |
| Grenzfall (2:1) | 360 | 36,9 % [32,1 %; 42,0 %] |
| Klassifikator sicher | 1.281 | 12,6 % [10,9 %; 14,5 %] |
| Klassifikator unsicher | 112 | 42,0 % [33,2 %; 51,2 %] |

*Wilson-Intervalle. Grenzfall = die drei Panel-Modelle sind nicht einstimmig; unsicher = kalibrierte Wahrscheinlichkeit unter der Schwelle der unsichersten 10 % im Pool. Abweichung heißt nicht Fehler: die Referenz stammt von Sprachmodellen (D39 Regel 11).*


**T13** Neue TF2-Messung: Veränderung 2022 → 2024, Gegenproben und Zerlegung

| Variante | Δ G | Δ U | Δ U − Δ G |
|---|---|---|---|
| Hauptmessung, korrigiert [95-%-KI] | −82,5 % [−84,1; −80,8] | −67,8 % [−72,1; −63,5] | +14,7 Pp. [+8,9; +20,4] |
| Hauptmessung, gezählt | −82,3 % | −66,6 % | +15,7 Pp. |
| ohne die unsicheren 10 % | −82,6 % | −65,9 % | +16,7 Pp. |
| nur Score ≥ 1 | −79,2 % | −69,2 % | +9,9 Pp. |
| ohne KI-Tag und KI-Erwähnung | −82,6 % | −67,5 % | +15,1 Pp. |
| Placebo 2019 → 2021, korrigiert | −21,4 % | −22,1 % | −0,7 Pp. [−0,8; −0,7] |
| Zerlegung U-Anteil 2022 → 2024: gesamt / zwischen / innerhalb der Tags (Pp.) |  |  | +14,14 / +3,91 / +10,23 |
| Zerlegung U-Anteil 2022 → 2024: zwischen / innerhalb der Längen |  |  | +3,27 / +10,87 |
| Zerlegung U-Anteil 2019 → 2021: gesamt / zwischen / innerhalb der Tags (Pp.) |  |  | +0,01 / −0,38 / +0,39 |
| Zerlegung U-Anteil 2019 → 2021: zwischen / innerhalb der Längen |  |  | −0,29 / +0,30 |

*Δ = Veränderung der Fragen in %; Δ U − Δ G in Prozentpunkten (D34). Gegenproben gezählt, ohne Korrektur. „Ohne die unsicheren 10 %“ gültig. Zerlegung nach Kitagawa (1955): zwischen = andere Mischung der Tags bzw. Längen, innerhalb = anderer U-Anteil in denselben Tags bzw. Längen; beide Teile ergeben die Gesamtänderung.*
