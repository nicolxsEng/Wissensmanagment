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
- **Sonstige (S):** keine konkrete Problemlösungsfrage, z. B. Meinungs- oder Empfehlungsfragen (nur bei den Text-Messungen). **Bewusst eng:** Fragen zwischen G und U sind Grenzfälle, nicht S. Die Sprachmodelle ordnen ≈ 5 % der Fragen als S ein, der Klassifikator nur ≈ 1 %, weil er S aus 16 Beispielen lernte. Die gezählten S-Anteile sind deshalb zu niedrig.

> **Stand 03.12.2026 (D39):** TF2 wird neu gemessen: Einordnung je Frage aus Text + Tags durch drei Sprachmodelle und einen Klassifikator, geprüft an einer gesperrten Prüfmenge von 1.400 Fragen (AP17–AP24). **Bis dahin ist keine der drei Messungen unten die Hauptmessung, alle sind Gegenproben.** Wie die Tags festgelegt wurden, wie viele Fragen G, U oder S sind und was ein Grenzfall ist: [docs/methode_tf2.md](docs/methode_tf2.md).

**Ergebnis in einem Satz:** Bis 2022 bleibt das Verhältnis von G zu U acht Jahre lang fast gleich. Ab 2023 schrumpfen beide stark, Umgebungsfragen aber weniger, deshalb steigt ihr Anteil. Das zeigen alle drei Messwege.

### Ablauf: drei Messwege, jeder für sich

Die drei Wege werden **nie zusammengezählt**. Jede Frage hat je Weg genau ein Ergebnis. Widersprechen sich zwei Wege bei einer Frage, zählt sie im einen als G und im anderen als U.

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
- Gescheitert ist das an der Menge (nur 3 S-Testfragen), nicht am Verfahren. Deshalb wird dieser Weg in D39 mit rund 4.250 Fragen neu aufgebaut.

### Modelle

| Modell | Was ist das? | Aufgabe | Güte |
|---|---|---|---|
| **Qwen3.5-9B** + **Phi-4 14B** (lokal, Ollama) | Sprachmodelle (9 bzw. 14 Mrd. Parameter) | Tags und Lernbeispiele einordnen | κ = 0,22 (Tags), 0,55 (Texte), 0,59 (Texte mit Tags) |
| **Ministral 3 14B** (lokal) | Sprachmodell eines dritten Herstellers | prüft den Konsens der beiden | κ = 0,85 / 0,82 / 0,90, gestützt (nur eindeutige Fälle) |
| **SetFit** (all-mpnet-base-v2) | **kein Sprachmodell**: kleines Satzmodell (≈ 110 Mio. Parameter) + log. Regression, gibt nur ein Label aus | ordnet alle 1,29 Mio. Fragen ein | Macro-F1 **0,76** (nur G/U: 0,89); 88 % Übereinstimmung mit dem Modellkonsens bei eindeutigen Fragen |
| TF-IDF + log. Regression | zählt Wörter | Konkurrent | Macro-F1 0,58 |
| Zero-Shot (DeBERTa-v3-large) | ohne Training | Konkurrent | Macro-F1 0,51 |

*κ: 0 = Zufall, 1 = volle Übereinstimmung, ab 0,61 „gut“. Macro-F1 ab 0,70 galt als ausreichend.*
*Warum SetFit statt Qwen für alle Fragen: Qwen bräuchte ≈ 10 s je Frage, für 1,29 Mio. Fragen also ≈ 140 Tage. SetFit lernt mit wenigen Beispielen und schafft ≈ 39 Fragen pro Sekunde.*

### Zahlen (2022 → 2024)

| Messweg | Grundlagen | Umgebung | Unterschied | Anteil U an G + U |
|---|---|---|---|---|
| Tags | 56.056 → 10.282 (−82 %) | 7.110 → 1.996 (−72 %) | **+9,7 Pp.** | 11 % → 16 % |
| Text (AP10), gezählt | 71.901 → 12.169 (−83 %) | 32.538 → 10.716 (−67 %) | +16,0 Pp. | 31 % → 47 % |
| Text (AP10), korrigiert | −84 % | −61 % | +23 Pp. | 26 % → 46 % |
| Text mit Tags (D35), gezählt | 76.483 → 13.619 (−82 %) | 28.546 → 9.424 (−67 %) | +15,2 Pp. | 27 % → 41 % |
| *zum Vergleich: 2019 → 2021* | *Text −21 %, Tags −16 %* | *Text −23 %, Tags −13 %* | *−1,6 / +2,4 Pp.* | *flach* |

- **Unterschied** = Veränderung U minus Veränderung G. Positiv heißt: Umgebungsfragen gehen weniger stark zurück.
- Zufallsgruppen erreichen +9,7 Pp. nur selten (p = 0,004). Der Placebo-Zeitraum ist unauffällig (p = 0,51).
- Die Richtung ist in allen Wegen gleich, die Größe hängt vom Messweg ab. Tags erfassen nur 14 U-Tags und damit weniger U-Fragen.

### Diagramme

![Zusammensetzung aller Fragen](figures/F25_zusammensetzung.png)

*F25 (bis AP24 eine Gegenprobe: Text-Weg AP10, nicht die Hauptmessung):* Oben steht jede Frage 2015–2026, eingeordnet nach Fragetext; die Balkenhöhe ist die echte Zahl der Fragen. Unten dieselben Fragen als Anteil: Umgebung 30–31 % bis 2022, dann 42 % und 46 %. Der schwarze Strich ist die Grenze G/U nach der Korrektur. 2025/2026 sind heller dargestellt (wenige Fragen, nur Bestätigung).

![Vorher und nachher](figures/F26_vorher_nachher.png)

*F26:* Vor ChatGPT schrumpfen beide Gruppen fast gleich stark. Danach schrumpft Umgebung in allen drei Messwegen deutlich weniger.

![Anteil Umgebung je Messweg](figures/F27_anteil_umgebung_messwege.png)

*F27 (Anhang):* Anteil Umgebung je Messweg. Die Niveaus sind verschieden, der Verlauf ist gleich: flach bis 2022, dann Anstieg. Das graue Band zeigt die Spannweite 2015–2022. Bei den Tags stieg der Anteil schon vor 2022 leicht.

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
