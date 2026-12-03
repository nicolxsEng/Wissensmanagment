# Methodenblatt TF2: Wie werden Grundlagen- und Umgebungsfragen gemessen?

*Stand 03.12.2026 (AP24). Verbindlich für die neue Messung sind **D39**, **D40** (Prüfung durch ein viertes Modell), **D41** (Rechenregeln) und **D42** (technische Anpassungen) in `docs/entscheidungen.md`; Befunde und Begründungen stehen in `docs/plan_tf2.md`. Abschnitte 1–4 und 6–7 beschreiben die bisherigen Wege; die Ergebnisse der neuen Messung stehen in Abschnitt 5.1. Alle Zahlen stammen aus den Dateien in `data/processed/`, `results/` und `tables/`.*

**TF2:** Wie entwickeln sich Grundlagen- und Umgebungsfragen vor ChatGPT und in den Jahren danach?

---

## 1 Kurz gesagt

| | Weg 1: nur Tags | Weg 2: nur Text | Weg 3: Text + Tags („Mixed“) |
|---|---|---|---|
| **Was wird eingeordnet?** | 269 Tags | jede Frage | jede Frage |
| **Bisher** | AP05/AP07 | AP10, D36 | D35, D36 |
| **Rolle bis AP24** | Gegenprobe | Gegenprobe | Gegenprobe (D35); **neu aufgebaut in D39** |
| **Rolle nach AP24** | Gegenprobe | Gegenprobe | **Hauptmessung**: beide Kriterien aus D39 erfüllt (03.12.2026; (a) κ = 0,69, (b) Macro-F1 0,77) |

Seit AP24 (03.12.2026) ist **Text + Tags (D39) die Hauptmessung**; Tag-Weg, Text-Weg (AP10) und die erste Fassung von Text + Tags (D35) sind Gegenproben. Frühere Texte nennen die Tags „Hauptmessung“ (D25/D35); diese Rolle hat D39 aufgehoben, weil der Tag-Weg nur einen kleinen Teil der Umgebungsfragen erfasst (Abschnitt 6). Die Abbildung F25 zeigt seit AP24 die Hauptmessung (vorher den Text-Weg AP10).

---

## 2 Definitionen

Grundlage: Kodierleitfäden `docs/kodierleitfaden_tags.md` (v0.2) und `docs/kodierleitfaden_fragen.md` (v0.3).

| Kategorie | Bedeutung | Beispiele |
|---|---|---|
| **Grundlagen (G)** | Die Lösung lässt sich aus der Frage selbst ableiten: Code, Daten, Fehlermeldung, gewünschtes Ergebnis oder allgemeines Programmierwissen. Eine kompetente Person braucht keinen Zugriff auf den Rechner der fragenden Person. | SQL-Abfrage liefert falsches Ergebnis; Algorithmus zu langsam; falsche Verwendung einer Bibliotheksfunktion |
| **Umgebung (U)** | Die Lösung hängt an der Umgebung der fragenden Person: Betriebssystem, installierte Versionen, Konfiguration, Build- und Paketwerkzeuge, Container, Server, Netzwerk, Rechte, Cloud- und externe Dienste. | Paket lässt sich nicht installieren; Verbindung zur Datenbank schlägt fehl; Verhalten ändert sich nach Versionswechsel |
| **Sonstige (S)** | Keine konkrete Problemlösungsfrage: Meinung, Empfehlung, Vergleich ohne Problem, Konzept ohne Aufgabe, unverständlich. | „Welche Bibliothek sollte ich nehmen?“ |
| **K** (nur Tags) | Tag ohne eindeutige Zuordnung: umfasst beides in großer Zahl (z. B. ganze Programmiersprachen) oder passt in keine Kategorie. | – |

- **Sonstige ist bewusst eng.** Eine Frage, die zwischen G und U liegt, ist ein **Grenzfall**, nicht S. Deshalb sind höchstens etwa 5 % der Fragen S (Abschnitt 4.3).
- **Grenzfall:** Die Sprachmodelle ordnen die Frage verschieden ein. Bisher hieß das „Qwen ≠ Phi-4“; in der neuen Runde (D39) heißt es „die drei Panel-Modelle sind nicht einstimmig“ (`2:1`). Ohne jede Mehrheit (`keine`) bekommt eine Frage kein Label.
- **Abweichung** = anderes Label als die Mehrheit der Sprachmodelle. Von „Fehler“ sprechen wir nur gegen menschliche Urteile (D39 Regel 11).

---

## 3 Wie die drei Wege funktionieren

### 3.1 Weg 1: Tags (AP03–AP07)

**Auswahl der 269 Tags.**
1. Alle Tags der klassischen Fragen im Oktober 2022, nachdem Synonyme auf ihren Haupt-Tag abgebildet wurden (D15: alte Fragen tragen oft noch ein Synonym, das Stack Overflow bei neuen Fragen automatisch umleitet; ohne Zusammenführen entstünden Sprünge am Schnitt).
2. Davon alle mit **mindestens 150 Fragen im Oktober 2022**: 269 Tags (ohne Zusammenführen wären es 272, wie im Exposé). 2022 ist das Basisjahr des Vergleichs.
3. Folge der Auswahl im Jahr 2022: In diesem Jahr tragen die meisten Fragen einen der Tags; davor und danach weniger (Tabelle 4.1). Ein Teil des scheinbaren Anstiegs der G-Fragen vor 2022 ist deshalb ein Auswahleffekt.

**Einordnung der Tags.**
- Zwei lokale Sprachmodelle verschiedener Entwickler, **Qwen3.5-9B** und **Phi-4 14B**, ordnen jeden Tag unabhängig als G, U oder K ein (Ollama, Temperatur 0, fester Seed).
- Sie sehen nur den **Tag-Namen und einen Auszug aus dem Tag-Wiki**, keine Fragezahlen, Jahre oder Entwicklungen (Blindheit, CLAUDE.md Regel 4).
- Anweisung: Prompt `config/prompts/tags.md` **v3** = Leitfaden Tags v0.2. Die wichtigsten Regeln:
  - **Leitfrage:** Ergibt sich die Lösung einer typischen Frage mit diesem Tag aus der Frage selbst, oder hängt sie an der Umgebung?
  - **Sprachregel:** ganze Programmiersprachen → K.
  - **Zwei-Drittel-Regel:** G oder U nur, wenn schätzungsweise mindestens zwei Drittel der typischen Fragen in diese Kategorie fallen; sonst K.
  - Frameworks und Bibliotheken nach ihrer typischen Frage (Verwendung → G, Einrichtung → U); versionierte Tags meist U; Abfragesprachen G.
- Geschärft wurde der Prompt **nur an 40 Tags außerhalb der 269** (10 Übungstags, 30 Tags mit 100–149 Fragen). Die zweite Runde war vorab als endgültig festgelegt (D25).

**Ergebnis der Einordnung (Runde 2, T4a):**

| Qwen \ Phi-4 | G | U | K |
|---|---|---|---|
| G | **155** | 26 | 40 |
| U | 0 | **14** | 4 |
| K | 20 | 1 | 9 |

- Übereinstimmung 66 %, **Cohens κ = 0,22** [0,11; 0,33]; das Kriterium 0,61 ist nicht erfüllt.
- **In eine Gruppe kommt nur, wo beide gleich entscheiden: 155 G-Tags, 14 U-Tags.** Die übrigen 100 Tags (9 beide K, 91 uneinig) gehören zu keiner Gruppe. Liste: T5.
- Prüfung durch ein drittes Modell (Ministral 3 14B, D29/D30): 40 Tags (alle 14 U, 26 zufällige G) ohne Kenntnis der anderen Urteile, κ = 0,85. Es stützt also die Tags, bei denen sich Qwen und Phi-4 einig waren. Die strittigen Tags ordnet es ebenso uneinheitlich ein.
- Warum κ niedrig ist, obwohl die Modelle die Tags fast gleich ordnen (Spearman der geschätzten G-Anteile 0,81): Phi-4 schätzt im Mittel etwa 10 Punkte weniger G, und die Abweichungen liegen an der Zwei-Drittel-Schwelle. Bei sehr ungleichen Kategorien fällt κ außerdem niedrig aus (Kappa-Paradox).

**Zählen der Fragen.**
- Eine Frage zählt als G, wenn sie mindestens einen G-Tag hat, und als U, wenn sie mindestens einen U-Tag hat.
- Mit Tags aus beiden Gruppen zählt sie in beiden. Ohne Gruppen-Tag zählt sie in keiner.

### 3.2 Weg 2: nur Text (AP09, AP10, D36)

1. **Stichprobe:** 600 zufällige klassische Fragen (50 je Oktober 2015–2026) und 30 Kalibrierungsfragen.
2. **Einordnung:** Qwen und Phi-4 lesen Titel, Text und Code-Auszug (höchstens 3.000 Zeichen), **ohne Tags, Jahr und Score**, und vergeben G, U oder S. Prompt `fragen` v2 = Leitfaden Fragen v0.2. Kalibriert nur an den 30 Kalibrierungsfragen.
3. **Übereinstimmung:** κ = 0,55, 76 %.
4. **Referenz = Konsens:** 456 Fragen (G 272, U 168, S 16); 143 uneinig und 1 ungültig blieben weg. Ministral stützte den Konsens an 100 Fragen (κ = 0,82).
5. **Klassifikator:**
   - 335 Fragen zum Lernen, 121 als gesperrte Testmenge (davon nur 3 S).
   - SetFit (`all-mpnet-base-v2`) gewann mit Macro-F1 0,76 [0,56; 0,94].
   - Übereinstimmung mit dem Modellkonsens: 88 % der eindeutigen Testfragen.
6. **Vollerhebung (D36):** Das neu trainierte Modell ordnete **alle 1.291.695 klassischen Fragen 2015–2026** ein. Gezählt wurde ohne Hochrechnung. Die Korrektur der Anteile (Forman 2008) beruht auf der Konfusionsmatrix der 121 Testfragen.

### 3.3 Weg 3: Text + Tags, erste Fassung (D35, D36)

- Ablauf wie Weg 2, nur sahen die Sprachmodelle zusätzlich die **Tags** (Prompt `fragen_tags` v1, Leitfaden v0.3: „Tags sind Kontext, keine Entscheidung“).
- **Übereinstimmung:** κ = 0,59.
- **Konsens:** 477 Fragen (G 323, U 138, S 16). Ministral stützte ihn (κ = 0,90).
- **Klassifikator:** Testmenge 123 Fragen, davon 3 S. Bester Klassifikator: SetFit **ohne** Tags mit Macro-F1 0,60. Kein Verfahren erkannte eine S-Testfrage; nur G/U: 0,91.
- **Ergebnis:** Kriterium ≥ 0,70 verfehlt, deshalb nur Gegenprobe. Eine Korrektur war nicht bestimmbar, daher nur rohe Zahlen.
- **Was D39 daraus macht:** Weg 3 wird mit größeren Mengen neu aufgebaut (Abschnitt 5).

---

## 4 Wie viele Fragen sind G, U, S?

Klassische Fragen im Oktober, alle Fragen gezählt (keine Stichprobe), ohne Korrektur. 2025 und 2026 haben wenige Fragen und gelten nur als Bestätigung.

### 4.1 Weg 1: Fragen mit Gruppen-Tag

| Jahr | Fragen | mit G-Tag | mit U-Tag | davon mit G- und U-Tag | ohne Gruppen-Tag |
|---|---|---|---|---|---|
| 2015 | 186.030 | 76.779 (41,3 %) | 8.154 (4,4 %) | 1.313 (0,7 %) | 102.410 (55,1 %) |
| 2016 | 175.227 | 76.738 (43,8 %) | 8.576 (4,9 %) | 1.459 (0,8 %) | 91.372 (52,1 %) |
| 2017 | 169.633 | 78.582 (46,3 %) | 8.657 (5,1 %) | 1.451 (0,9 %) | 83.845 (49,4 %) |
| 2018 | 160.371 | 73.681 (45,9 %) | 9.278 (5,8 %) | 1.465 (0,9 %) | 78.877 (49,2 %) |
| 2019 | 152.587 | 73.523 (48,2 %) | 9.327 (6,1 %) | 1.734 (1,1 %) | 71.471 (46,8 %) |
| 2020 | 141.748 | 73.282 (51,7 %) | 9.248 (6,5 %) | 1.897 (1,3 %) | 61.115 (43,1 %) |
| 2021 | 118.763 | 61.873 (52,1 %) | 8.076 (6,8 %) | 1.718 (1,4 %) | 50.532 (42,5 %) |
| 2022 | 105.739 | 56.056 (53,0 %) | 7.110 (6,7 %) | 1.630 (1,5 %) | 44.203 (41,8 %) |
| 2023 | 52.333 | 24.952 (47,7 %) | 4.192 (8,0 %) | 960 (1,8 %) | 24.149 (46,1 %) |
| 2024 | 23.161 | 10.282 (44,4 %) | 1.996 (8,6 %) | 461 (2,0 %) | 11.344 (49,0 %) |
| 2025 | 5.221 | 2.068 (39,6 %) | 406 (7,8 %) | 87 (1,7 %) | 2.834 (54,3 %) |
| 2026 | 882 | 310 (35,1 %) | 49 (5,6 %) | 10 (1,1 %) | 533 (60,4 %) |

*Quelle: `data/processed/group_index.csv` (Runde 2, klassische Fragen). „davon mit G- und U-Tag“ ist in beiden Spalten davor enthalten.*

### 4.2 Weg 2 und Weg 3: Fragen je Kategorie aus dem Text

| Jahr | Fragen | G Text | U Text | S Text | G Text + Tags | U Text + Tags | S Text + Tags |
|---|---|---|---|---|---|---|---|
| 2015 | 186.030 | 126.537 (68,0 %) | 55.224 (29,7 %) | 4.269 (2,3 %) | 134.789 (72,5 %) | 48.454 (26,0 %) | 2.787 (1,5 %) |
| 2016 | 175.227 | 117.902 (67,3 %) | 53.676 (30,6 %) | 3.649 (2,1 %) | 126.213 (72,0 %) | 46.734 (26,7 %) | 2.280 (1,3 %) |
| 2017 | 169.633 | 113.668 (67,0 %) | 52.563 (31,0 %) | 3.402 (2,0 %) | 121.818 (71,8 %) | 45.740 (27,0 %) | 2.075 (1,2 %) |
| 2018 | 160.371 | 107.037 (66,7 %) | 50.377 (31,4 %) | 2.957 (1,8 %) | 114.703 (71,5 %) | 43.860 (27,3 %) | 1.808 (1,1 %) |
| 2019 | 152.587 | 102.422 (67,1 %) | 47.499 (31,1 %) | 2.666 (1,7 %) | 109.665 (71,9 %) | 41.304 (27,1 %) | 1.618 (1,1 %) |
| 2020 | 141.748 | 96.979 (68,4 %) | 42.909 (30,3 %) | 1.860 (1,3 %) | 103.393 (72,9 %) | 37.292 (26,3 %) | 1.063 (0,7 %) |
| 2021 | 118.763 | 80.542 (67,8 %) | 36.615 (30,8 %) | 1.606 (1,4 %) | 85.955 (72,4 %) | 31.934 (26,9 %) | 874 (0,7 %) |
| 2022 | 105.739 | 71.901 (68,0 %) | 32.538 (30,8 %) | 1.300 (1,2 %) | 76.483 (72,3 %) | 28.546 (27,0 %) | 710 (0,7 %) |
| 2023 | 52.333 | 29.761 (56,9 %) | 21.947 (41,9 %) | 625 (1,2 %) | 32.789 (62,7 %) | 19.207 (36,7 %) | 337 (0,6 %) |
| 2024 | 23.161 | 12.169 (52,5 %) | 10.716 (46,3 %) | 276 (1,2 %) | 13.619 (58,8 %) | 9.424 (40,7 %) | 118 (0,5 %) |
| 2025 | 5.221 | 2.291 (43,9 %) | 2.896 (55,5 %) | 34 (0,7 %) | 2.685 (51,4 %) | 2.519 (48,2 %) | 17 (0,3 %) |
| 2026 | 882 | 428 (48,5 %) | 440 (49,9 %) | 14 (1,6 %) | 475 (53,9 %) | 400 (45,4 %) | 7 (0,8 %) |

*Quelle: T7c (`data/processed/text_counts_all.csv`). „Text“ = AP10, „Text + Tags“ = D35 (erste Fassung). Gezählt, ohne Korrektur; die Abweichung des Klassifikators bleibt (Abschnitt 6).*

### 4.3 Warum nur ≈ 1 % Sonstige?

Das liegt am **Klassifikator**, nicht an den Daten. Bei den Sprachmodellen selbst sind es etwa 5 % (Trainingsteil der 600 Fragen, mit Tags):

| Wer | Anteil Sonstige |
|---|---|
| Qwen3.5-9B | 6,4 % |
| Phi-4 14B | 4,4 % |
| Ministral 3 14B | 5,3 % |
| Mehrheit der drei | 4,9 % |
| SetFit auf allen Fragen 2022 | 1,2 % (Text) bzw. 0,7 % (Text + Tags) |

- **Mehr als ≈ 5 % sind nicht zu erwarten,** weil S eng definiert ist (Abschnitt 2).
- **Dass der Klassifikator noch weniger S vergibt,** hat einen einfachen Grund: Er lernte S aus nur **16 Beispielen** und wurde an **3** S-Fragen getestet.
- **Die neue Runde (D39)** zieht deshalb rund 4.250 Fragen statt 600. Erwartet werden ≈ 140 S-Fragen im Training und ≈ 70 in der Prüfmenge.

---

## 5 Die neue Messung (D39, AP19–AP24)

![F28 Ablaufdiagramm](../figures/F28_ablauf_tf2.png)

*F28: Die drei Messwege von allen klassischen Fragen bis zur Zählung, mit den tatsächlichen Zahlen aus AP19–AP22.*

1. **Stichprobe:** Trainingspool von 200 Fragen je Jahr (2.400) plus die 450 alten Trainingsfragen.
   - Dazu eine **gesperrte Prüfmenge** von 100 Fragen je Jahr, 2022 und 2024 je 200 (1.400).
   - Alles Zufallsstichproben aus allen klassischen Fragen 2015–2026, ohne die 630 schon kodierten.
   - Die alte Testmenge bleibt unberührt.
2. **Panel:** Qwen, Phi-4 und Ministral ordnen jede Frage ein, mit demselben, unveränderten Prompt und derselben Ansicht wie D35 (Titel, Tags, Text, Code; kein Jahr, kein Score).
   - Label = Mehrheit.
   - Grenzfälle (`2:1`) bleiben drin und werden getrennt ausgewertet.
3. **Prüfung der Referenz:** durch ein Modell außerhalb des Panels (D40).
   - Ein viertes Sprachmodell eines weiteren Entwicklers ordnet alle 1.400 Prüffragen mit demselben Prompt ein, ohne die Urteile des Panels zu kennen.
   - Es wird vor dem Lauf nach den Kriterien K1–K7 aus `docs/modellwahl.md` ausgewählt.
   - Kriterium (a): κ(viertes Modell, Panel-Mehrheit) ≥ 0,61.
   - Keine Person prüft die Einordnungen (D30, D40). Eine menschliche Prüfung war möglich, das Team hat wegen des Aufwands darauf verzichtet.
4. **Klassifikator:** Er liest Titel, Text, Code **und Tags**.
   - Gewählt wird nur per Kreuzvalidierung auf dem Trainingspool.
   - Seine Wahrscheinlichkeiten werden kalibriert.
   - Er wird genau einmal auf der Prüfmenge gemessen. Kriterium (b): Macro-F1 ≥ 0,70.
5. **Alle Fragen:** Label und Wahrscheinlichkeiten für alle 1.291.695 klassischen Fragen.
6. **Zählen und korrigieren:** Gezählt wird je Jahr. Korrigiert wird je Zeitraum (2015–2022, 2023–2024, 2025–2026) mit der Abweichung in der Prüfmenge desselben Zeitraums (Prediction-Powered Inference), mit 95-%-Intervall. Gezählte und korrigierte Werte stehen nebeneinander.
7. **Zerlegung und Gegenproben:**
   - Welcher Teil der Veränderung liegt zwischen den Tags, welcher innerhalb der Tags?
   - Wie viel hängt an der Textlänge?
   - Wie sieht es ohne die unsicheren 10 % aus, mit Score ≥ 1 und ohne KI-Fragen?
   - Tags und Text allein laufen als Gegenproben mit.
8. **Rolle:**
   - (a) und (b) erfüllt: Text + Tags ist die Hauptmessung.
   - Sonst: alle drei Wege nebeneinander, Aussagen nur, wo alle in dieselbe Richtung zeigen.

### 5.1 Was herauskam (03.12.2026)

Alle Zahlen aus `results/tf2_mixed/` (`panel.md`, `fehler.md`, `bericht.md`) und `results/kennzahlen.json` (`tf2.haupt`).

1. **Stichprobe und Panel (AP19):** 4.250 Fragen, 1 ungültige Antwort von 12.750. Einstimmig 3.122, Grenzfälle (`2:1`) 1.103, ohne Mehrheit 25 (fehlen in Training und Bewertung, D41). Fleiss-κ 0,64; der Anteil der Grenzfälle steigt von 24 % (2015–2022) auf 29 % (ab 2023).
2. **Kriterium (a):** Gemma 4 12B gegen die Panel-Mehrheit κ = **0,69** [0,65; 0,72], n = 1.393 → **erfüllt**. Einstimmige Fragen κ = 0,82, Grenzfälle κ = 0,34; je Zeitraum 0,69 / 0,69 / 0,65.
3. **Klassifikator (AP20):** Kreuzvalidierung auf 2.832 Pool-Fragen: TF-IDF 0,66, **SetFit 0,74**, DeBERTa 0,74 → SetFit (stand fest, bevor die Prüfmenge geöffnet wurde). Kalibrierung: ECE 0,154 → 0,015; Schwelle „unsicher“ 0,80.
4. **Kriterium (b):** SetFit auf der Prüfmenge Macro-F1 **0,77** [0,72; 0,81] → **erfüllt**; F1 G/U/S 0,89/0,79/0,63. Abweichung vom Modellpanel 14,9 %: 2015–2022 12,4 %, 2023–2024 19,8 %, 2025–2026 19,1 %; einstimmig 7,3 %, Grenzfälle 36,9 %; unsicher 42,0 % gegen sicher 12,6 % (F29, T12).
5. **Alle Fragen (AP21):** 1.291.695 Fragen in 63 min; Summe je Jahr stimmt; zweiter Lauf auf 10.000 Fragen: alle Labels gleich (größte Abweichung einer Wahrscheinlichkeit 6 · 10⁻⁶).
6. **Zählen und korrigieren (AP22):** 2022 → 2024 Grundlagen −82,5 % [−84,1; −80,8], Umgebung −67,8 % [−72,1; −63,5], **Differenz +14,7 Pp. [+8,9; +20,4]**; Anteil Umgebung an G + U 30,0 % → 44,1 % [39,3; 48,9]. Gezählt +15,7 Pp., Forman +15,3 Pp. Placebo 2019 → 2021: −0,7 Pp. (das Intervall ist sehr eng, weil beide Jahre denselben Korrekturterm haben; es zeigt deshalb nur die Unsicherheit dieses Terms, nicht mögliche Unterschiede der Abweichung zwischen 2019 und 2021). Fortschreibung 2015–2022: Anteil U an G + U 2024 +46,7 % über dem erwarteten Wert, oberhalb des Vorhersageintervalls.
7. **Zerlegung und Gegenproben (AP23):** Veränderung des U-Anteils an allen Fragen 2022 → 2024 +14,1 Pp.: zwischen den Tags +3,9, innerhalb der Tags +10,2; nach Länge +3,3 bzw. +10,9. Placebo 2019 → 2021: +0,0 Pp. Differenz U − G ohne die unsicheren 10 % +16,7 Pp. (gültig, weil „unsicher“ nachweislich häufiger abweicht), ohne KI-Fragen +15,1 Pp., nur Score ≥ 1 +9,9 Pp. In allen 20 häufigsten Tags steigt der U-Anteil (F30).
8. **Rolle:** Hauptmessung (D39 Regel 8).

**Wie man das liest:** Umgebungsfragen gehen 2022 → 2024 weniger stark zurück als Grundlagenfragen, und das zeigt sich vor allem *innerhalb* derselben Tags, nicht nur durch eine andere Mischung der Technologien. Vor ChatGPT (2019 → 2021) gibt es diesen Unterschied nicht. Das ist eine Beschreibung; eine Ursache lässt sich aus diesen Daten nicht ableiten.

**Technische Anmerkungen (D42):** Der erste AP20-Lauf brach durch einen Treiberfehler der Grafikkarte ab; TF-IDF und SetFit wurden übernommen, das Skript setzt seitdem nach einem Abbruch fort. DeBERTa lief mit Gradient Checkpointing (gleiche Einstellungen, weniger Grafikspeicher).

---

## 6 Wie viele Fragen weichen ab, und was ist mit „10 % weglassen“?

**Heutiger Stand, nur gegen das Urteil der Sprachmodelle** (Trainingsteil der 600 Fragen; die gesperrte Testmenge wurde nicht benutzt):

| Fragen | Anteil an allen | Abweichung des Klassifikators von der Modellmehrheit |
|---|---|---|
| eindeutig (Qwen = Phi-4) | 76–80 % | ≈ 11–12 % |
| Grenzfall (Qwen ≠ Phi-4) | 20–24 % (nach 2022 mehr) | ≈ 32–43 % |
| **alle, grob geschätzt** | 100 % | **≈ 17 %, also etwa jede sechste Frage** (± ≈ 5 Pp.) |

- Die früher genannten „88 %“ sind die **Übereinstimmung mit dem Modellkonsens bei eindeutigen Fragen**, nicht die Trefferquote über alle Fragen.
- Gegen menschliche Urteile ist die Quote unbekannt und bleibt es (D30, D40). Die neue Runde misst die Abweichung vom Modellpanel auf einer Zufallsstichprobe und prüft das Panel mit einem vierten Modell.
- **Warum wir die „falschen 10 %“ nicht einfach weglassen können:**
  - Welche Fragen falsch eingeordnet sind, weiß man nur in der Prüfmenge. Für alle übrigen Fragen kann man nur die weglassen, bei denen das Modell **unsicher** ist.
  - Der bisherige Klassifikator ist auch bei Grenzfällen zu ≈ 95 % „sicher“, er erkennt seine Unsicherheit also nicht. Deshalb kalibriert ihn die neue Runde.
  - Weil es nach 2022 mehr Grenzfälle gibt, würden nach 2022 mehr Fragen wegfallen. Weglassen ist daher eine **Gegenprobe mit Grenzen** (AP23), keine Hauptmessung. Die Hauptmessung korrigiert stattdessen je Zeitraum (AP22).

---

## 7 Grenzen jedes Wegs

| Weg | Grenze | Folge für die Deutung |
|---|---|---|
| Tags | geringe Übereinstimmung (κ = 0,22), nur 14 U-Tags; 42–60 % der Fragen ohne Gruppen-Tag; Auswahl im Jahr 2022; sieht nur Verschiebungen **zwischen** Tags | misst „Fragen in typischen Umgebungs-Tags“, nicht Umgebungsfragen; kleinerer Unterschied zu erwarten |
| Text | Tags fehlen als Kontext; Grenzfälle nie geprüft; 3 S-Testfragen; Korrektur aus 121 Testfragen und einem anderen Modell als dem gezählten | Anteile mit unbekanntem, eher größerem Fehler; S zu selten |
| Text + Tags (D35) | Kriterium verfehlt, keine Korrektur bestimmbar | nur rohe Zahlen als Gegenprobe |
| Text + Tags (D39) | Referenz bleibt ein Modellurteil, geprüft nur durch ein weiteres Modell (D40); Sprachmodelle können Verzerrungen teilen | „Abweichung“ statt „Fehler“; Grenze im Paper nennen |
| alle | Score, Schließung und gelöschte Fragen sind heutiger Stand; ein Oktober je Jahr | Gegenprobe Score ≥ 1; 2025/2026 nur Bestätigung |

Gemeinsam ist allen Wegen: Nach 2022 steigt der Anteil Umgebung. Bis 2022 ist er in den beiden Text-Wegen stabil; bei den Tags steigt er schon vorher leicht. Die Größe hängt vom Weg ab (2022 → 2024: Tags +9,7 Pp., Text +16,0 Pp., Text + Tags erste Fassung +15,2 Pp. Unterschied der Veränderung U − G). Das ist eine Beschreibung, keine Ursachenaussage.

---

## 8 Textbausteine für das Methodenkapitel

*Zahlen eingesetzt am 03.12.2026 (AP24) aus `results/kennzahlen.json`. Wortlaut frei anpassen.*

**3b Grundlagen- und Umgebungsfragen:**
> Wir unterscheiden Grundlagenfragen, deren Lösung sich aus der Frage selbst ableiten lässt, von Umgebungsfragen, deren Lösung von der technischen Umgebung der fragenden Person abhängt (Betriebssystem, Versionen, Konfiguration, Werkzeuge, Dienste). Fragen ohne konkretes Problem gelten als Sonstige. Die Einordnung folgt einem Kodierleitfaden mit Entscheidungsweg und Grenzfällen (Anhang B).

**3d Messung je Frage (Hauptmessung, Kriterien erfüllt):**
> Eine geschichtete Zufallsstichprobe von 4.250 klassischen Fragen wurde von drei lokal betriebenen Sprachmodellen dreier Entwickler (Qwen3.5-9B, Phi-4 14B, Ministral 3 14B) unabhängig nach dem Leitfaden eingeordnet; sie sahen Titel, Text, Code-Auszug und Tags, aber weder Jahr noch Score. Referenz ist die Mehrheit der drei Modelle (73,5 % einstimmig, 26,0 % Grenzfälle, 0,6 % ohne Mehrheit; Fleiss-κ 0,64). Ein Klassifikator, ausgewählt per Kreuzvalidierung auf 2.832 Fragen (SetFit; Macro-F1 0,74), ordnete anschließend alle 1.291.695 klassischen Fragen 2015–2026 ein. Auf einer vorab gesperrten Prüfmenge von 1.400 Fragen (1.393 mit Mehrheit) erreichte er einen Macro-F1 von 0,77 [0,72; 0,81] und wich in 14,9 % der Fälle von der Modellmehrheit ab (12,4 % bis 2022, 19,5 % danach; bei einstimmigen Fragen 7,3 %, bei Grenzfällen 36,9 %). Die gezählten Anteile wurden je Zeitraum (2015–2022, 2023–2024, 2025–2026) mit der Abweichung in der Prüfmenge korrigiert (Prediction-Powered Inference; Angelopoulos et al. 2023); 95-%-Intervalle stammen aus 2.000 Bootstrap-Ziehungen der Prüffragen. Alle Regeln und Kriterien waren vor dem ersten Lauf festgelegt.

**3d Gegenproben:**
> Als Gegenproben dienen zwei einfachere Messungen: die Zuordnung der 269 häufigsten Tags zu Grundlagen- und Umgebungs-Tags durch zwei Sprachmodelle (155 bzw. 14 Tags, κ = 0,22) und ein Klassifikator, der nur den Fragetext ohne Tags liest. Eine Zerlegung zeigt, welcher Teil der Veränderung auf Verschiebungen zwischen Tags und welcher auf Veränderungen innerhalb der Tags entfällt.

**3e Evaluation:**
> Die Referenz wurde von einem vierten Sprachmodell eines weiteren Entwicklers (Gemma 4 12B, Google) an allen 1.400 Prüffragen geprüft, ohne Kenntnis der Panel-Urteile (κ = 0,69 [0,65; 0,72]; Kriterium 0,61 vorab festgelegt; bei einstimmigen Fragen 0,82, bei Grenzfällen 0,34). Da alle Einordnungen von Sprachmodellen stammen, berichten wir Abweichungen von der Modellmehrheit, keine Fehlerquoten; eine Prüfung an menschlichen Urteilen, wie sie Pangakis et al. (2023) empfehlen, fand nicht statt.

**4b Ergebnis TF2:**
> Von Oktober 2022 bis Oktober 2024 ging die Zahl der Grundlagenfragen um 82,5 % zurück (95-%-Intervall −84,1 bis −80,8 %), die der Umgebungsfragen um 67,8 % (−72,1 bis −63,5 %). Umgebungsfragen schrumpften damit um 14,7 Prozentpunkte weniger stark (8,9 bis 20,4); ihr Anteil an Grundlagen- und Umgebungsfragen stieg von 30,0 % auf 44,1 %, nachdem er von 2015 bis 2022 nahezu konstant bei 30 % gelegen hatte. Im Vergleichszeitraum 2019–2021 vor der Veröffentlichung von ChatGPT unterscheiden sich beide Gruppen kaum (−0,7 Prozentpunkte). Ohne Korrektur, mit der Korrektur nach Forman (2008), ohne unsicher eingeordnete Fragen und ohne Fragen mit KI-Bezug bleibt der Unterschied zwischen 14,7 und 16,7 Prozentpunkten; nur bei Fragen mit positivem Score ist er kleiner (9,9). Rund drei Viertel der Verschiebung (10,2 von 14,1 Prozentpunkten) liegen innerhalb derselben Tags und gehen nicht auf eine veränderte Mischung der Technologien zurück. Die drei einfacheren Messwege zeigen ohne Korrektur dieselbe Richtung (9,7 bis 16,0 Prozentpunkte). Die Daten beschreiben diese Veränderung; sie erlauben keinen Schluss auf ihre Ursache.

**5 Grenzen:**
> Die Referenz der Hauptmessung beruht auf Sprachmodellen, die gemeinsame Verzerrungen haben können. Grenzfälle zwischen Grundlagen und Umgebung sind häufig (26 %) und nach 2022 häufiger (24 % bis 2022, 29 % danach); ihre Abweichung wird getrennt berichtet. Die Messung beschreibt Veränderungen, sie erklärt sie nicht.
