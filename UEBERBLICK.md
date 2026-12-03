# Überblick: Stack Overflow vor und nach ChatGPT

*Stand 01.12.2026. Kurzfassung des ganzen Projekts, gegliedert nach den drei Teilfragen. Details stehen in `results/ergebnisse.md` und `docs/entscheidungen.md`.*

**Forschungsfrage:** Wie haben sich Umfang, Antwortverhalten und Inhalte der Fragen auf Stack Overflow
vor ChatGPT (Nov. 2022) und in den Jahren danach verändert, insbesondere der Anteil von
Grundlagen- und Umgebungsfragen?

Die Ergebnisse beschreiben nur. Ob ChatGPT die Ursache ist, zeigen die Daten nicht.
Hauptvergleich ist **Okt. 2022 → Okt. 2024**. 2025/2026 dienen nur zur Bestätigung, weil es dort wenige Fragen gibt.

## Grundlage für alle drei Teilfragen: die Daten

- Über die **Stack Exchange API** wurden alle Fragen aus dem **Oktober jedes Jahres 2008–2026** geladen: **2.013.828 Fragen** aus 19 Monaten.
- **Klassische Fragen 2015–2026: 1.291.695.** Die neuen Fragetypen ab Okt. 2025 sind getrennt gezählt (41 bzw. 67 Fragen).
- **Datenprüfung:** 20 Fragen und 10 Antworten wurden erneut abgefragt und mit der Website verglichen. Alle Abweichungen ließen sich erklären.

---

## TF1: Umfang und Antwortverhalten

*Wie entwickeln sich Fragen und Antworten, und weicht der Verlauf nach ChatGPT vom Trend ab?*

### Ablauf
1. Kennzahlen je Oktober berechnet: Fragen, Antworten je Frage, unbeantwortet, Antwort in 24 h, akzeptierte Antwort, Wartezeit, Antwortende. Antworten zählen nur, wenn sie in den ersten **7 Tagen** kamen; so sind alte und neue Jahre vergleichbar.
2. Den **Trend 2015–2022** fortgeschrieben, mit 95-%-Vorhersageintervall. Gefragt wird: Liegen 2023–2026 außerhalb dieses Intervalls?
3. Gegenproben: segmentierte Regression und nur Fragen mit Score ≥ 1.

### Modelle
Keine KI-Modelle, nur Statistik: Regression mit Python/statsmodels.

### Zahlen (2022 → 2024)

| Kennzahl | 2022 | 2024 | Veränderung | außerhalb des Trends? |
|---|---|---|---|---|
| **Fragen** | 105.739 | 23.161 | **−78 %** | ja (−76 % unter Trend) |
| Antworten je Frage | 0,95 | 0,87 | −8 % | nein |
| Unbeantwortet | 27,5 % | 32,0 % | +4,6 Pp. | ja |
| Antwort in 24 h | 64,4 % | 55,8 % | −8,6 Pp. | ja |
| Akzeptierte Antwort | 38,0 % | 33,0 % | −5,0 Pp. | ja |
| Wartezeit (Median) | 0,9 h | 2,6 h | ×2,9 | ja |
| Antwortende (Konten) | 30.538 | 8.623 | −72 % | – |

*Pp. = Prozentpunkte. 2026 gibt es nur noch 949 Fragen.*

### Diagramme
![Fragen gegen den Trend](figures/F02_fragen_trend.png)

![Antwortverhalten](figures/F03_antwortverhalten.png)

---

## TF2: Grundlagen und Umgebung

*Wie entwickeln sich die Anteile beider Fragearten vor ChatGPT und danach?*

- **Grundlagen (G):** Die Lösung steht in der Frage selbst, z. B. Schleifen, Algorithmen, SQL, reguläre Ausdrücke.
- **Umgebung (U):** Die Lösung hängt am Rechner der fragenden Person, z. B. Betriebssystem, Versionen, Build, Docker, Cloud.
- **Sonstige (S):** keine konkrete Problemlösungsfrage, z. B. Meinungs- oder Empfehlungsfragen (nur bei den Text-Messungen). **Bewusst eng:** Fragen zwischen G und U sind Grenzfälle, nicht S. Beim Text-Weg (AP10) ordnen die Sprachmodelle ≈ 5 % der Fragen als S ein, der Klassifikator nur ≈ 1 %, weil er S aus 16 Beispielen lernte; diese S-Anteile sind zu niedrig. In der Hauptmessung (D39) lernt SetFit S aus 120 Beispielen: Das Panel ordnet ≈ 4 % als S ein, SetFit gezählt 3–4 %, nach der Korrektur ≈ 3 % (F1 für S auf der Prüfmenge 0,63).

> **Stand 03.12.2026 (D39–D42): Die Hauptmessung steht.** Jede Frage wird aus Text + Tags eingeordnet. Beide vorab festgelegten Kriterien sind erfüllt: (a) die Referenz des Modellpanels hält der Prüfung durch ein viertes Modell stand, κ = 0,69; (b) der Klassifikator erreicht auf der gesperrten Prüfmenge Macro-F1 0,77. Die drei bisherigen Wege sind jetzt Gegenproben. Einzelheiten: [docs/methode_tf2.md](docs/methode_tf2.md), [results/tf2_mixed/bericht.md](results/tf2_mixed/bericht.md).

**Ergebnis in einem Satz:** Bis 2022 liegt der Anteil Umgebung an Grundlagen + Umgebung acht Jahre lang bei 30 %. Von 2022 bis 2024 gehen Grundlagenfragen um 82 % zurück, Umgebungsfragen um 68 %. Umgebungsfragen schrumpfen also um **14,7 Prozentpunkte [8,9; 20,4] weniger stark**, und ihr Anteil steigt auf 44 % (korrigiert). Alle vier Messwege zeigen dieselbe Richtung; der Placebo-Zeitraum 2019 → 2021 ist flach.

### Ablauf: vier Messwege, jeder für sich

Die Wege werden **nie zusammengezählt**. Jede Frage hat je Weg genau ein Ergebnis. Widersprechen sich zwei Wege bei einer Frage, zählt sie im einen als G und im anderen als U.

**Hauptmessung: Text + Tags (D39, AP17–AP24)**
1. **Stichprobe:** 4.250 Zufallsfragen 2015–2026: 2.850 zum Lernen (Pool), **1.400 als gesperrte Prüfmenge** (100 je Jahr, 2022 und 2024 je 200).
2. **Panel:** Qwen, Phi-4 und Ministral lesen Titel, Text, Code und Tags, aber nicht Jahr und Score. Die **Mehrheit ist die Referenz**: 3.122 Fragen einstimmig, 1.103 Grenzfälle (2:1), 25 ohne Mehrheit (weggelassen). Fleiss-κ 0,64.
3. **Prüfung der Referenz, Kriterium (a):** Gemma 4 12B (Google, vierter Hersteller) ordnet alle 1.400 Prüffragen ein, ohne die Panel-Urteile zu kennen: κ = 0,69 [0,65; 0,72], Schwelle 0,61 → **erfüllt**. Bei Grenzfällen nur κ = 0,34: Sie sind auch zwischen Modellen strittig.
4. **Klassifikator wählen:** TF-IDF, SetFit und DeBERTa werden nur per Kreuzvalidierung auf dem Pool verglichen, **SetFit gewinnt** (Macro-F1 0,74). Erst danach wird die Prüfmenge geöffnet, für jedes Verfahren genau einmal.
5. **Kriterium (b):** SetFit erreicht auf der Prüfmenge Macro-F1 **0,77 [0,72; 0,81]**, Schwelle 0,70 → **erfüllt**. Abweichung vom Modellpanel 15 %: bei einstimmigen Fragen 7 %, bei Grenzfällen 37 %; 2015–2022 12 %, ab 2023 ≈ 20 %.
6. **Alle Fragen:** SetFit ordnet alle 1.291.695 Fragen ein (63 min). Ein zweiter Lauf auf 10.000 Fragen ergibt dieselben Labels.
7. **Korrektur je Zeitraum:** gezählter Anteil + (Anteil laut Panel − Anteil laut SetFit) in den Prüffragen desselben Zeitraums (2015–2022, 2023–2024, 2025–2026); 95-%-Intervall aus 2.000 Bootstrap-Ziehungen. Weil die Abweichung ab 2023 höher ist, wird je Zeitraum korrigiert.

**Weg 1: Tags (bis D39 Hauptmessung, jetzt Gegenprobe)**
1. **Tags einordnen:** Qwen und Phi-4 ordnen die **269 Tags** mit ≥ 150 Fragen im Okt. 2022 einzeln in G, U oder „keins“ ein. Sie sehen nur Name und Beschreibung des Tags, keine Zahlen.
2. **Nur Übereinstimmung zählt:** **155 G-Tags, 14 U-Tags.** Wo die Modelle uneinig sind, kommt der Tag in keine Gruppe.
3. **Prüfung:** Ministral ordnet 40 Tags ohne Kenntnis der anderen Urteile ein: κ = 0,85, gestützt (geprüft wurden nur Tags, bei denen Qwen und Phi-4 einig waren).
4. **Fragen zählen:** Eine Frage mit ≥ 1 G-Tag zählt als G, mit ≥ 1 U-Tag als U, mit beiden in beiden. Rund 40 % der Fragen haben keinen Gruppen-Tag und zählen nicht mit.
5. **Absichern:** 10.000 Zufallsgruppen gleicher Größe, einzelne Tags weglassen, Placebo-Zeitraum 2019 → 2021.

**Weg 2: Fragetext (AP10, Gegenprobe)**
1. **Lernbeispiele:** 600 zufällige Fragen (50 je Jahr 2015–2026). Qwen und Phi-4 lesen Titel und Text, aber **ohne Tags, Jahr und Score**, und vergeben G/U/S.
2. **Einig → Referenz, uneinig → weggelassen:** **456 einig**, **143 uneinig**, 1 ungültig. Die Uneinigen werden weder zum Lernen noch zum Testen verwendet.
3. **Prüfung:** Ministral ordnet 100 Konsensfragen ein: κ = 0,82, gestützt (nur eindeutige Fragen; Grenzfälle wurden nie geprüft).
4. **Klassifikator wählen:** 335 Fragen zum Lernen, **121 als gesperrte Testmenge**. Drei Verfahren werden je einmal getestet, **SetFit gewinnt** (Macro-F1 0,76).
5. **Alle Fragen einordnen (D36):** SetFit vergibt für **alle 1.291.695 Fragen** je ein Label (≈ 20 h). Gezählt, nicht hochgerechnet. Auch Grenzfälle wie die 143 uneinigen bekommen ein Label.
6. **Fehler herausrechnen:** Im Test landen ≈ 10 % der G-Fragen bei U und ≈ 11 % der U-Fragen bei G. Die Korrektur nach Forman (2008) rechnet das für die Anteile je Jahr zurück.

**Weg 3: Fragetext, Referenz mit Tags (D35, Gegenprobe)**
- Wie Weg 2, nur sehen die Sprachmodelle beim Einordnen zusätzlich die Tags: **477 einig, 123 uneinig** (weggelassen), Prüfung κ = 0,90.
- SetFit erreicht hier nur Macro-F1 0,60 (Kriterium 0,70), deshalb nur Gegenprobe. Eine Korrektur ist nicht bestimmbar (keine S-Testfrage erkannt), es gibt nur rohe Zahlen.
- Gescheitert ist das an der Menge (nur 3 S-Testfragen), nicht am Verfahren. Deshalb wurde dieser Weg in D39 mit 4.250 Fragen neu aufgebaut: Das ist die Hauptmessung oben.

### Modelle

| Modell | Was ist das? | Aufgabe | Güte |
|---|---|---|---|
| **Qwen3.5-9B** + **Phi-4 14B** (lokal, Ollama) | Sprachmodelle (9 bzw. 14 Mrd. Parameter) | Tags und Lernbeispiele einordnen; seit D39 im Panel | κ = 0,22 (Tags), 0,55 (Texte), 0,59 (Texte mit Tags); Panel D39 Fleiss-κ 0,64 |
| **Ministral 3 14B** (lokal) | Sprachmodell eines dritten Herstellers | prüft den Konsens der beiden; seit D39 drittes Panel-Modell | κ = 0,85 / 0,82 / 0,90, gestützt (nur eindeutige Fälle) |
| **Gemma 4 12B** (lokal) | Sprachmodell eines vierten Herstellers (Google) | prüft die Panel-Mehrheit der Hauptmessung (D40) | κ = 0,69 [0,65; 0,72] auf 1.393 Prüffragen, Grenzfälle eingeschlossen |
| **SetFit** (all-mpnet-base-v2) | **kein Sprachmodell**: kleines Satzmodell (≈ 110 Mio. Parameter) + log. Regression, gibt nur ein Label aus | ordnet alle 1,29 Mio. Fragen ein (AP10 und Hauptmessung) | Hauptmessung: Macro-F1 **0,77** [0,72; 0,81], 85 % Übereinstimmung mit der Panel-Mehrheit, Grenzfälle eingeschlossen. AP10: 0,76 (nur eindeutige Fragen) |
| DeBERTa-v3-base | kleines Textmodell (≈ 184 Mio. Parameter), lernt aus den Stimmenanteilen des Panels | Konkurrent (D39) | Macro-F1 0,74 (Kreuzvalidierung), 0,75 (Prüfmenge) |
| TF-IDF + log. Regression | zählt Wörter | Konkurrent | Macro-F1 0,58 (AP10), 0,73 (D39) |
| Zero-Shot (DeBERTa-v3-large) | ohne Training | Konkurrent (AP10) | Macro-F1 0,51 |

*κ: 0 = Zufall, 1 = volle Übereinstimmung, ab 0,61 „gut“. Macro-F1 ab 0,70 galt als ausreichend.*
*Warum SetFit statt Qwen für alle Fragen: Qwen bräuchte ≈ 10 s je Frage, für 1,29 Mio. Fragen also ≈ 140 Tage. SetFit lernt mit wenigen Beispielen und schafft auf dem PC ≈ 330 Fragen pro Sekunde (auf dem Mac ≈ 39).*

### Zahlen (2022 → 2024)

| Messweg | Grundlagen | Umgebung | Unterschied | Anteil U an G + U |
|---|---|---|---|---|
| **Text + Tags (D39, Hauptmessung), korrigiert** | **−82,5 %** [−84,1; −80,8] | **−67,8 %** [−72,1; −63,5] | **+14,7 Pp.** [+8,9; +20,4] | **30 % → 44 %** |
| Text + Tags (D39), gezählt | 74.389 → 13.136 (−82 %) | 28.607 → 9.541 (−67 %) | +15,7 Pp. | 28 % → 42 % |
| Tags | 56.056 → 10.282 (−82 %) | 7.110 → 1.996 (−72 %) | +9,7 Pp. | 11 % → 16 % |
| Text (AP10), gezählt | 71.901 → 12.169 (−83 %) | 32.538 → 10.716 (−67 %) | +16,0 Pp. | 31 % → 47 % |
| Text (AP10), korrigiert | −84 % | −61 % | +23 Pp. | 26 % → 46 % |
| Text mit Tags (D35), gezählt | 76.483 → 13.619 (−82 %) | 28.546 → 9.424 (−67 %) | +15,2 Pp. | 27 % → 41 % |
| *zum Vergleich: 2019 → 2021* | *D39 −21 %, Text −21 %, Tags −16 %* | *D39 −22 %, Text −23 %, Tags −13 %* | *D39 −0,7, Text −1,6, Tags +2,4 Pp.* | *flach (D39 30 % → 30 %)* |

- **Unterschied** = Veränderung U minus Veränderung G. Positiv heißt: Umgebungsfragen gehen weniger stark zurück.
- **Korrigiert** = Anteil je Jahr nach der Korrektur je Zeitraum, mit 95-%-Intervall. Gezählt und mit der Korrektur nach Forman ergibt sich fast dasselbe (+15,7 bzw. +15,3 Pp.).
- **Gegenproben der Hauptmessung** (gezählt): ohne die unsicheren 10 % +16,7 Pp., ohne KI-Tag und KI-Erwähnung +15,1 Pp., nur Fragen mit Score ≥ 1 +9,9 Pp. Die Richtung bleibt überall gleich.
- **Zerlegung:** Von +14,1 Pp. mehr Umgebungsanteil 2022 → 2024 kommen +10,2 Pp. aus einem höheren U-Anteil *innerhalb* derselben Tags und nur +3,9 Pp. aus einer anderen Mischung der Tags (F30). Dass einfach andere Technologien gefragt werden, erklärt also nur einen kleinen Teil.
- Zufallsgruppen erreichen beim Tag-Weg +9,7 Pp. nur selten (p = 0,004). Der Placebo-Zeitraum ist unauffällig (p = 0,51).
- Die Richtung ist in allen Wegen gleich, die Größe hängt vom Messweg ab. Tags erfassen nur 14 U-Tags und damit weniger U-Fragen.
- Der Anteil Umgebung an G + U liegt 2024 um 47 % über der Fortschreibung des Trends 2015–2022 (oberhalb des Vorhersageintervalls). Beschrieben wird eine Veränderung, keine Ursache.

### Diagramme

![Zusammensetzung aller Fragen](figures/F25_zusammensetzung.png)

*F25 (Hauptmessung, D39):* Oben steht jede Frage 2015–2026, eingeordnet aus Text + Tags (gezählt); die Balkenhöhe ist die echte Zahl der Fragen. Unten dieselben Fragen als Anteil: Umgebung 26–27 % bis 2022, dann 37 % und 41 % (gezählt). Der schwarze Strich mit senkrechter Linie ist die Grenze G/U nach der Korrektur je Zeitraum mit 95-%-Intervall. 2025/2026 sind heller dargestellt (wenige Fragen, nur Bestätigung).

![Vorher und nachher](figures/F26_vorher_nachher.png)

*F26:* Vor ChatGPT schrumpfen beide Gruppen in allen vier Messwegen fast gleich stark. Danach schrumpft Umgebung überall deutlich weniger; die Hauptmessung (oben) zeigt dazu das 95-%-Intervall.

![Anteil Umgebung je Messweg](figures/F27_anteil_umgebung_messwege.png)

*F27 (Anhang):* Anteil Umgebung an G + U je Messweg; bei der Hauptmessung korrigiert, mit 95-%-Band. Die Niveaus sind verschieden, der Verlauf ist gleich: flach bis 2022, dann Anstieg. Das graue Band zeigt die Spannweite 2015–2022. Bei den Tags stieg der Anteil schon vor 2022 leicht.

![Abweichung auf der Prüfmenge](figures/F29_abweichung_pruefmenge.png)

*F29 (Methode):* Wie oft SetFit auf den 1.393 Prüffragen ein anderes Label vergibt als die Panel-Mehrheit. Bei Grenzfällen und bei Fragen, die SetFit selbst als unsicher markiert, ist die Abweichung deutlich höher; ab 2023 ist sie höher als davor. Deshalb wird je Zeitraum korrigiert.

![Zerlegung nach Tags](figures/F30_zerlegung_tags.png)

*F30:* Links die Veränderung des Umgebungsanteils, zerlegt: 2022 → 2024 kommt der größte Teil (+10,2 von +14,1 Pp.) aus einem höheren U-Anteil innerhalb derselben Tags; 2019 → 2021 ändert sich fast nichts. Rechts der U-Anteil der 20 häufigsten Tags 2022 und 2024: Er steigt in jedem dieser Tags.

### Was das Ergebnis einschränkt

- **Abweichung des Klassifikators:** Auf eindeutigen Fragen weicht SetFit in 12 % vom Modellkonsens ab, bei Grenzfällen in 32–43 %. Grob geschätzt weicht damit etwa jede sechste Frage (≈ 17 %) vom Urteil der Sprachmodelle ab. Für Anteile wird das korrigiert, für einzelne Fragen nicht. Die Korrektur setzt gleiche Fehlerquoten in allen Jahren voraus.
- **Grenzfälle:** Bei rund einem Viertel der Lernbeispiele waren die Sprachmodelle uneinig. Solche Fragen fehlen in Training und Test, bekommen im Vollauf aber trotzdem ein Label. Die echte Fehlerquote ist deshalb unbekannt und eher höher.
- **„Richtig“ heißt: wie der Konsens zweier Sprachmodelle,** nicht wie ein Mensch (D30).

---

## TF3: Inhalte

*Welche Themen prägen die Fragen, und wie oft ist KI selbst das Thema?*

### Ablauf
1. **Textlänge:** Median der Zeichen ohne Code je Jahr, gegen den Trend 2015–2022; auch je Gruppe.
2. **KI-Tags:** Fragen mit einem von **26 KI-Tags** gezählt (z. B. `chatgpt`, `openai-api`, `langchain`).
3. **Themen:**
   - Zwei Verfahren bilden aus den Fragetiteln je **30 Themen**.
   - Qwen benennt jedes Thema.
   - Qwen und Phi-4 prüfen je Thema 10 weitere Titel. Ein Thema gilt als **bestätigt**, wenn beide Modelle ≥ 8 von 10 Titeln passend finden.

### Modelle

| Modell | Aufgabe | Ergebnis |
|---|---|---|
| **BERTopic** (all-MiniLM-L6-v2) | Themen bilden (Gewinner) | 1 von 30 Themen bestätigt |
| NMF | Themen bilden (Konkurrent) | 0 von 30 bestätigt |
| **Qwen3.5-9B** | Themen benennen | – |
| **Qwen3.5-9B** + **Phi-4 14B** | Themen prüfen | – |

Textlänge und KI-Tags werden ohne Modell gezählt.

### Zahlen (2022 → 2024)

| Kennzahl | 2022 | 2024 | Veränderung |
|---|---|---|---|
| **Textlänge (Median, Zeichen)** | 426 | 589 | **+38 %**, über dem Trend |
| davon Grundlagen / Umgebung | 420 / 483 | 587 / 643 | in beiden Gruppen länger |
| Fragen mit KI-Tag | 0,1 % | 0,7 % | 2026: 1,8 % |
| Themen bestätigt | – | – | **nur 1 von 30, daher nur als Hinweis** |

Größter Zuwachs: „C++ compilation and linking errors“ (+4,0 Pp.). Größter Rückgang: „Array iteration and indexing“ (−3,4 Pp.). Beide Themen sind nicht bestätigt.

### Diagramme
![Textlänge](figures/F17_textlaenge.png)

![KI-Bezug](figures/F18_ki_bezug.png)

---

## Grenzen, die für alles gelten

- Alle Einordnungen stammen von **lokalen Sprachmodellen**. Keine Person hat sie geprüft; so ist es mit der Betreuerin abgesprochen (D30). Es wurde keine Cloud-KI genutzt.
- Je Jahr gibt es nur einen Oktober und keine Vergleichsplattform. 2025/2026 haben wenige Fragen.
- Es gibt keine Aussage zu Ursachen, nur zeitliches Zusammenfallen mit ChatGPT.
- Claude Code wurde für Programmierung, Planung und Literaturabgleich eingesetzt (`docs/ki_einsatz.md`).

## Wo finde ich was?

| Was | Wo |
|---|---|
| Alle Zahlen kurz | `results/ergebnisse.md`, `results/kennzahlen.json` |
| Alle Entscheidungen mit Begründung (D01–D36) | `docs/entscheidungen.md` |
| Wer/welches Modell hat was gemacht | `docs/ki_einsatz.md` |
| Abbildungen und Tabellen | `figures/` (22), `tables/tabellen.md` (15) |
| Plan und Status | `plan.md`, `AUFGABEN_TEAM.md` |
| Alles neu berechnen | `make all` |
