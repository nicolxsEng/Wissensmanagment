# Plan: TF2 überarbeiten – eine saubere Hauptmessung aus Text + Tags („Mixed“)

*Entwurf 02.12.2026, vom Team freigegeben am 02.12.2026. **Verbindlich ist D39** in `docs/entscheidungen.md` (03.12.2026, vor jedem Lauf von AP19); bei Widerspruch gilt D39. AP17–AP24 stehen in `plan.md`; AP17 und AP18 sind erledigt (03.12.2026). E1 ist entschieden: Variante B, ein viertes Modell prüft die Referenz (D40, 03.12.2026). Das Methodenblatt ist `docs/methode_tf2.md`.*

**TF2:** Wie entwickeln sich Grundlagen- und Umgebungsfragen vor ChatGPT und in den Jahren danach?

Vorgaben aus dem Gespräch mit der Betreuerin:
- Die drei Wege (nur Tags, nur Text, Mixed) findet sie gut. Wir sollen uns aber **auf einen Weg konzentrieren**; „Mixed“ findet sie am besten, ist aber offen.
- Wenn etwa 10 % falsch eingeordnet sind, könnte man diese weglassen.
- Darstellung wie bisher (D34): absolute Zahlen, echte Anteile, Veränderung in %.

---

## 0 Kurzfassung

1. **Empfehlung: Mixed wird die Hauptmessung, aber neu aufgebaut.** Der bisherige Mixed-Lauf (D35) ist methodisch richtig gedacht, scheiterte aber an zu kleinen Mengen: Die Testmenge hatte nur **3** Sonstige-Fragen, der Klassifikator lernte Sonstige aus **16** Beispielen. Das Kriterium Macro-F1 ≥ 0,70 war deshalb gar nicht messbar.
2. **Die wichtigste Lücke ist die Fehlerquote.** Die „88 % richtig“ gelten nur für Fragen, bei denen sich beide Sprachmodelle einig waren. Bei den **Grenzfällen (20–24 % aller Fragen)** stimmt der Klassifikator nur in **57–68 %** mit der Mehrheit der drei Modelle überein. Grob geschätzt weicht damit **jede sechste Frage (≈ 17 %)** vom Urteil der Sprachmodelle ab. Gegen menschliche Urteile ist die Quote unbekannt.
3. **„Nur 1 % Sonstige“ ist ein Fehler des Klassifikators, nicht der Daten.** Die drei Sprachmodelle ordnen ≈ 5 % der Fragen als Sonstige ein, der Klassifikator 2022 nur 0,7 % (Mixed) bzw. 1,2 % (Text).
4. **Weglassen der unsicheren 10 % funktioniert mit dem jetzigen Modell nicht.** SetFit ist sich auch bei Grenzfällen zu 95 % „sicher“, erkennt also nicht, wo es sich irrt. Außerdem gibt es nach 2022 mehr Grenzfälle; Weglassen ist dann nicht neutral.
5. **Der Tag-Weg misst etwas anderes.** Er erfasst nur 14–16 % der Fragen, die der Text als Umgebung erkennt, und sieht nur Verschiebungen *zwischen* Tags. Ein großer Teil der Veränderung passiert aber *innerhalb* der Tags (Umgebungsanteil in Fragen mit Grundlagen-Tag: 18 % im Mittel 2015–2022, 33 % im Jahr 2024). Das erklärt, warum Tags einen kleineren Unterschied zeigen (+9,7 statt +15 Pp.).
6. **Neuer Aufbau:** größere Zufallsstichprobe (≈ 4.250 Fragen), Einordnung durch drei Sprachmodelle mit Mehrheitsentscheid, eigene gesperrte Prüfmenge (1.400 Fragen), Klassifikator mit Text **und** Tags und mit echten Wahrscheinlichkeiten, Anwendung auf alle 1,29 Mio. Fragen, **Fehlerkorrektur je Zeitraum mit 95-%-Intervall**, Zerlegung „zwischen/innerhalb der Tags“. Tags allein und Text allein bleiben Gegenproben.
7. **Aufwand:** etwa eine Nacht und ein Tag Rechenzeit auf dem PC, 2–3 Arbeitstage mit Claude Code. Dazu, falls erlaubt, 2–2,5 h je Person für einen kleinen menschlichen Goldstandard.
8. **Vorher zu beheben:** Phi-4 läuft auf dem PC zurzeit gar nicht (Ollama-Einstellung, Abschnitt 2, B9).

---

## 1 Ist-Stand in Zahlen

### 1.1 Was die drei Wege messen

| | Weg 1: nur Tags (AP05/AP07) | Weg 2: nur Text (AP10) | Weg 3: Mixed (D35) |
|---|---|---|---|
| **Was wird eingeordnet?** | 269 Tags (≥ 150 Fragen im Okt. 2022) | jede Frage | jede Frage |
| **Wer ordnet ein?** | Qwen + Phi-4, nur Übereinstimmung zählt | SetFit, gelernt von Qwen + Phi-4 | SetFit, gelernt von Qwen + Phi-4 |
| **Was sehen die Sprachmodelle?** | Tag-Name + Wiki-Auszug | Titel, Text, Code | Titel, Text, Code **und Tags** |
| **Was sieht der Klassifikator?** | – | Titel, Text, Code | Titel, Text, Code (**ohne Tags**: Gewinner um 0,001 vor „mit Tags“) |
| **Regel für eine Frage** | ≥ 1 G-Tag → G, ≥ 1 U-Tag → U, beides → beide, sonst keine Gruppe | Label des Klassifikators | Label des Klassifikators |
| **Kategorien** | G 155 Tags, U 14 Tags, Rest keine Gruppe | G, U, S | G, U, S |
| **Übereinstimmung der Modelle** | κ = 0,22 (66 %) | κ = 0,55 (76 %) | κ = 0,59 (80 %) |
| **Güte des Klassifikators** | – | Macro-F1 0,76 (121 Testfragen, davon 3 S) | Macro-F1 0,60 (123 Testfragen, davon 3 S, keine erkannt) |
| **Rolle bisher** | Hauptmessung | Gegenprobe (aber Hauptabbildung F25) | Gegenprobe |

### 1.2 Wie viele Fragen sind G, U, S? (Oktober 2022 → 2024, alle Fragen gezählt, D36)

| Weg | Grundlagen | Umgebung | Sonstige | nicht eingeordnet |
|---|---|---|---|---|
| Tags | 56.056 (53 %) → 10.282 (44 %) | 7.110 (6,7 %) → 1.996 (8,6 %) | – | 41,8 % → 49,0 % ohne Gruppen-Tag |
| Text (AP10) | 71.901 (68 %) → 12.169 (53 %) | 32.538 (31 %) → 10.716 (46 %) | 1.300 (1,2 %) → 276 (1,2 %) | – |
| Mixed (D35) | 76.483 (72 %) → 13.619 (59 %) | 28.546 (27 %) → 9.424 (41 %) | 710 (0,7 %) → 118 (0,5 %) | – |

Quellen: `results/groups.md`, `results/classify_all/bericht.md`, `tables/tabellen.md` (T6, T7c). Alle Jahre 2015–2026 stehen in T7c. Diese Zahlen sind vorhanden, aber nirgends zusammen erklärt (siehe AP18).

---

## 2 Befunde der Prüfung

Alle Zahlen in diesem Abschnitt sind am 02.12.2026 neu gerechnet, **nur auf dem Trainingsteil der 600 Fragen** (450 Fragen, `split == "train"`) oder auf allen Fragen. Die gesperrte Testmenge wurde nicht berührt.

### B1 Die Hauptmessung ist widersprüchlich benannt

`UEBERBLICK.md` und `results/ergebnisse.md` nennen die **Tags** Hauptmessung. Die Hauptabbildung F25 („Pflicht, Hauptabbildung TF2“) zeigt aber den **Text-Weg (AP10)**, der laut D35/D36 nur Gegenprobe ist. Für einen Leser ist unklar, welche Zahl gilt.
→ Wird mit der neuen Hauptmessung aufgelöst (AP24), bis dahin in AP18 klarstellen.

### B2 Die Fehlerquote ist zu optimistisch angegeben

- Die Testmenge enthält **nur Fragen, bei denen Qwen und Phi-4 gleich entschieden** haben. Grenzfälle fehlen dort, bekommen im Vollauf aber ein Label.
- Grenzfälle sind häufig, und **nach 2022 häufiger:**

  | Qwen ≠ Phi-4 | 2015–2022 | 2023–2026 |
  |---|---|---|
  | nur Text | 22 % | 31 % |
  | Text + Tags | 20 % | 23 % |

- Bei den Grenzfällen (nie im Training) stimmt SetFit mit der **Mehrheit der drei Modelle** (Qwen, Phi-4, Ministral) nur in **68 %** (AP10, n = 107) bzw. **57 %** (D35, n = 91) überein.
- Grobe Gesamtschätzung: 0,76 × 12 % + 0,24 × 32 % ≈ **17 %** (AP10) bzw. 0,80 × 11 % + 0,20 × 43 % ≈ **17 %** (D35) der Fragen weichen vom Urteil der Sprachmodelle ab. Unsicherheit etwa ±5 Pp., weil nur ≈ 100 Grenzfälle vorliegen.
- **Wichtig für die Deutung:** Wenn sich die Fehlerquote zwischen den Jahren ändert, kann ein Teil des Trends künstlich sein. Die bisherige Korrektur (Forman 2008) nimmt aber gleiche Fehler in allen Jahren an.

### B3 „Nur 1 % Sonstige“ ist ein Artefakt des Klassifikators

| Wer | Anteil Sonstige (Trainingsteil, Text + Tags) |
|---|---|
| Qwen | 6,4 % |
| Phi-4 | 4,4 % |
| Ministral | 5,3 % |
| Mehrheit der drei | 4,9 % |
| SetFit auf allen Fragen 2022 | 0,7 % (D35) bzw. 1,2 % (AP10) |

- Sonstige ist **eng definiert**: „keine konkrete Problemlösungsfrage“ (Meinung, Empfehlung, Konzept ohne Aufgabe, unverständlich). Fragen, die zwischen G und U liegen, sind *nicht* Sonstige, sondern Grenzfälle. Deshalb sind es nie viel mehr als ≈ 5 %.
- SetFit sah nur 16 Sonstige-Beispiele und sagt S deshalb kaum vorher. Die Testmenge hatte 3 S-Fragen; daran scheiterte das Kriterium von D35 (F1 S = 0). **Das Problem war die Stichprobengröße, nicht die Methode.**

### B4 Der Klassifikator weiß nicht, wann er unsicher ist

Mittlere Sicherheit von SetFit bei den Grenzfällen: **0,95 (AP10) bzw. 0,94 (D35).** Ein Weglassen der „unsichersten 10 %“ würde mit diesem Modell fast zufällige Fragen treffen. Dafür braucht es **kalibrierte Wahrscheinlichkeiten** (AP20).

### B5 Mixed nutzt die Tags bisher nur halb

Die Sprachmodelle sahen Tags, der Klassifikator aber nicht (Gewinner „ohne Tags“, Abstand 0,001). Gerade bei Grenzfällen entscheidet oft der Tag (z. B. `docker`, `azure`): Dort stimmt der D35-Klassifikator nur in 57 % mit der Mehrheit überein. **Logische Regel für den Neuaufbau:** Der Klassifikator bekommt dieselben Informationen wie die Sprachmodelle (Titel, Text, Code, Tags).

### B6 Die Korrektur der Anteile ist instabil

- Die Konfusionsmatrix stammt aus 121 Testfragen; die Zeile für Sonstige aus **3** Fragen. Die Korrektur hebt S 2022 von ≈ 1 % auf ≈ 4 %, das beruht praktisch auf einer Frage.
- Die Matrix stammt vom **Testmodell** (trainiert auf 335 Fragen), angewendet wurde aber ein **anderes Modell** (neu trainiert auf 456, bei D36 nochmals neu). Korrigiert wird also mit den Fehlern eines Modells, das nicht gezählt hat.
- Es gibt keine Intervalle für die korrigierten Anteile.
- Sie setzt gleiche Fehler in allen Jahren voraus; B2 zeigt, dass das fraglich ist.

### B7 Der Tag-Weg hat drei strukturelle Schwächen

1. **Geringe Übereinstimmung** (κ = 0,22) und nur **14** Umgebungs-Tags. Qwen ordnete überhaupt nur 18 Tags als U ein; die Zwei-Drittel-Regel lässt nur sehr eindeutige Tags durch.
2. **Geringe Abdeckung.** Von allen Fragen, die der Text 2015–2022 als Umgebung einordnet, tragen nur **14 % (AP10) bzw. 16 % (D35)** einen U-Tag. Die Tag-Regel erkannte in D35 nur 10 von 42 U-Testfragen.
3. **Auswahl im Jahr 2022 erzeugt einen Abdeckungsverlauf.** Die 269 Tags wurden nach ihrer Häufigkeit im Oktober 2022 gewählt. Deshalb ist die Abdeckung 2022 am höchsten:

   | | 2015 | 2019 | 2022 | 2024 | 2026 |
   |---|---|---|---|---|---|
   | Fragen ohne G- oder U-Tag | 55 % | 47 % | 42 % | 49 % | 60 % |
   | Fragen mit G-Tag | 41 % | 48 % | 53 % | 44 % | 35 % |

   Der Anstieg des G-Anteils vor 2022 ist also zum Teil ein Auswahleffekt, kein inhaltlicher Trend.
4. **Tags sehen nur Verschiebungen zwischen Tags.** Der Text zeigt, dass sich die Fragen *innerhalb* der Tags verändern (AP10, Anteil U):

   | Fragen mit … | 2015–2022 | 2024 |
   |---|---|---|
   | G-Tag | 18 % | 33 % |
   | U-Tag | 79 % | 87 % |
   | keinem Gruppen-Tag | 37 % | 51 % |

   Das ist ein inhaltlicher Befund, den nur die Kombination von Text und Tags zeigt (AP23).

### B8 Längere Texte hängen mit mehr Umgebung zusammen

Der Anteil U steigt mit der Textlänge (2022: kürzestes Fünftel 25 %, längstes 41 %), und die Texte werden nach 2022 länger (längstes Fünftel 2022: 20 % der Fragen, 2024: 37 %). Rechnet man 2024 auf die Längenverteilung von 2022 um, sinkt der U-Anteil von 46 % auf 43 %. **Rund ein Fünftel des Anstiegs (≈ 3 von 15 Pp.) hängt rechnerisch an der Länge**, der Rest liegt innerhalb gleich langer Fragen. Ob das ein Messartefakt oder echt ist (Umgebungsfragen brauchen mehr Kontext), lässt sich nur mit einer Prüfmenge je Zeitraum klären.

### B9 Reproduzierbarkeit auf dem PC

- **Phi-4 stürzt auf dem PC ab** (HTTP 500, `llama-server … 0xc0000409`). Ursache: Auf dem PC sind die Umgebungsvariablen `OLLAMA_FLASH_ATTENTION=1` und `OLLAMA_KV_CACHE_TYPE=q8_0` gesetzt, auf dem Mac nicht. Mit einem Ollama-Server **ohne** diese Variablen getestet (Port 11435, nur zum Test, danach gestoppt):

  | Modell | s je Frage (PC) | gleiche Labels wie auf dem Mac |
  |---|---|---|
  | Qwen3.5-9B | 0,60 | 11 / 12 |
  | Phi-4 14B | 0,74 | 12 / 12 |
  | Ministral 3 14B | 0,94 | 12 / 12 |

- Qwen hat auf dem PC einen **anderen Digest** (`56671c2ab938…`) als auf dem Mac (`d63f830f28d5…`, `results/llm_modelle.json`); Ollama 0.40.19 statt 0.40.16. Deshalb: alle neuen Labels in **einem** Lauf auf **einer** Maschine erzeugen und Digests neu protokollieren.
- Die neu trainierten SetFit-Modelle gaben nur 98,2 % bzw. 98,9 % dieselben Labels (D36). Training auf der GPU ist ohne Zusatzeinstellungen nicht bitgenau wiederholbar.

### B10 Kleinere Punkte

- Der Gewinner wurde auf der Testmenge gewählt (bester von mehreren Testwerten). Das überschätzt seine Güte leicht (Cawley & Talbot 2010). Besser: Auswahl per Kreuzvalidierung, Testmenge nur zum Messen.
- „Bestätigt“ durch Ministral (κ 0,82–0,90) heißt: Ministral stimmt bei den **eindeutigen** Fällen zu. Die Grenzfälle wurden nie geprüft. Im Text vorsichtiger formulieren („gestützt“).
- κ = 0,22 bei 66 % Übereinstimmung ist typisch für sehr ungleiche Kategorien (Kappa-Paradox, Feinstein & Cicchetti 1990). Zusätzlich Gwets AC1 berichten, ändert aber keine Entscheidung.
- Der Tag-Weg reagiert stark auf die Grundgesamtheit (nur Score ≥ 1: +2,7 statt +9,7 Pp.). Für die neue Hauptmessung dieselbe Gegenprobe rechnen.

---

## 3 Welcher Weg? Bewertung

| Kriterium | nur Tags | nur Text | Mixed (neu) |
|---|---|---|---|
| Misst das Konstrukt je Frage („Lösung hängt an der Umgebung“) | nein, nur typische Tag-Eigenschaft | ja | ja, mit dem Kontext der Fragenden |
| Deckt alle Fragen ab | nein (42–60 % ohne Gruppe) | ja | ja |
| Unabhängig vom Auswahljahr 2022 | nein (B7.3) | ja | ja |
| Sieht Veränderung innerhalb der Tags | nein | ja | ja |
| Fehlerquote messbar und je Zeitraum korrigierbar | nein | nur mit neuer Prüfmenge | ja (AP20, AP22) |
| Entspricht der Literatur (Kategorie je Frage aus Text, geprüft an Testmenge) | teilweise | ja | ja, plus Tags als Kontext |
| Wunsch der Betreuerin | – | – | ja |

**Ergebnis:** Mixed als Hauptmessung ist fachlich am besten begründet. **Tags allein** bleiben als Gegenprobe (vergleichbar mit Burtch et al. 2024 und del Rio-Chanona et al. 2024, die ebenfalls über Tags messen). **Text allein** bleibt als Gegenprobe und zeigt, was die Tags beitragen. Die Zerlegung (AP23) verbindet beide Sichten und erklärt, warum die Wege verschieden große Unterschiede zeigen.

---

## 4 Zielbild: So wird TF2 am Ende gemessen

> Jede klassische Frage 2015–2026 wird von einem Klassifikator anhand von Titel, Text, Code und Tags als Grundlagen-, Umgebungs- oder sonstige Frage eingeordnet. Der Klassifikator lernt von drei lokalen Sprachmodellen, die rund 2.850 zufällige Fragen nach demselben Leitfaden einordnen (Mehrheitsentscheid). Wie oft er abweicht, wird auf einer gesperrten Zufallsstichprobe von 1.400 Fragen gemessen, getrennt vor und nach ChatGPT. Mit dieser Stichprobe werden die gezählten Fragen je Zeitraum korrigiert, mit 95-%-Intervall. Tags allein und Text allein sind Gegenproben; die Zerlegung zeigt, welcher Teil der Veränderung zwischen den Tags und welcher innerhalb der Tags liegt.

```mermaid
flowchart TD
  A["1.291.695 klassische Fragen 2015–2026"] --> B["Zufallsstichprobe: 3.800 neue Fragen + 450 alte Trainingsfragen"]
  B --> C["Panel: Qwen, Phi-4, Ministral – sehen Titel, Text, Code, Tags; kein Jahr, kein Score"]
  C --> D{"Mehrheit?"}
  D -->|"3 von 3"| E["Label eindeutig"]
  D -->|"2 von 3"| F["Label per Mehrheit (Grenzfall)"]
  D -->|"keine"| G["ohne Label, nur gezählt"]
  E --> H["Trainingspool 2.850"]
  F --> H
  E --> I["Gesperrte Prüfmenge 1.400"]
  F --> I
  I --> J["Gültigkeit der Referenz: A) 200 Fragen Menschen oder B) viertes Modell"]
  H --> K["Klassifikator: Auswahl per Kreuzvalidierung, kalibriert"]
  K --> L["Einmal auf der Prüfmenge: Abweichung je Zeitraum und je Grenzfall"]
  K --> M["Alle 1,29 Mio. Fragen: Label + Wahrscheinlichkeit"]
  M --> N["Gezählt je Jahr"]
  L --> O["Korrektur je Zeitraum mit 95-%-Intervall"]
  N --> O
  O --> P["Hauptergebnis: Anzahl, Anteil, Veränderung in %"]
  M --> Q["Zerlegung: zwischen / innerhalb der Tags"]
  M --> R["Gegenproben: unsichere 10 % weglassen, Länge, Score ≥ 1, ohne KI-Fragen"]
```

**Warum das logisch zusammenpasst:**

1. **Gleiche Information für alle:** Sprachmodelle, Klassifikator und (falls erlaubt) Menschen sehen dieselbe Ansicht (Titel, Text, Code, Tags; kein Jahr, kein Score).
2. **Grenzfälle werden nicht mehr versteckt:** Sie bekommen ein Mehrheitslabel und kommen in Training *und* Prüfung. Ihre Fehlerquote wird getrennt berichtet.
3. **Die Prüfmenge ist eine echte Zufallsstichprobe** aus allen Fragen, nicht nur aus den eindeutigen. Nur so ist „x % falsch“ eine Aussage über alle Fragen.
4. **Korrektur je Zeitraum** statt einer Matrix für alle Jahre: Ändert sich die Fehlerquote nach 2022, wird das berücksichtigt.
5. **Zählen bleibt Hauptdarstellung** (wie die Betreuerin wollte); die Korrektur zeigt, wie stark der Messfehler die Zahl verschiebt.

---

## 5 Arbeitspakete

Laufzeiten für den PC (RTX 5070 Ti, Ollama mit Standardeinstellungen). Läufe über 10 Minuten werden vorher angekündigt und im Hintergrund gestartet (CLAUDE.md Regel 6).

### AP17 Rechenumgebung und Wiedergabe

- **Ziel:** Alle drei Kodiermodelle laufen auf dem PC wie auf dem Mac; Trainingsläufe sind wiederholbar.
- **Umsetzung:**
  - Ollama für Projektläufe **ohne** `OLLAMA_FLASH_ATTENTION` und `OLLAMA_KV_CACHE_TYPE` betreiben. Zwei Möglichkeiten: (a) die beiden Umgebungsvariablen in Windows entfernen und Ollama neu starten; (b) besser, weil die anderen Modelle unberührt bleiben: kleines Skript `scripts/ollama_projekt.ps1`, das einen zweiten Ollama-Server auf Port 11435 mit Standardeinstellungen startet; Projektläufe dann mit `OLLAMA_HOST=http://127.0.0.1:11435` (`config.OLLAMA_URL` liest das schon).
  - **Qwen angleichen (empfohlen):** Auf dem PC hat `qwen3.5:9b` einen anderen Digest als auf dem Mac. Das Mac-Modell lässt sich kopieren (Manifest und Blobs aus `~/.ollama/models` des Macs in den Modellordner des PCs); dann sind alle drei Modelle bitgleich mit den bisherigen Läufen. Geht das nicht, wird der neue Digest dokumentiert; alle neuen Labels stammen ohnehin aus einem Lauf.
  - `results/llm_modelle.json` um den PC-Stand ergänzen (Ollama-Version, Digests, Einstellungen, GPU, Treiber).
  - **Wiedergabe-Prüfung (Schnelltest):** Qwen und Phi-4 an den 30 Kalibrierungsfragen (Mac-Läufe `kal-fragen-tags_*`), Ministral an 30 Fragen des alten Trainingsteils (Mac-Lauf `pruef-fragen-tags_ministral`); Anteil gleicher Labels berichten. Der volle Vergleich folgt in AP19 auf den 450 alten Trainingsfragen.
  - **Bitgenaues Training:** `torch.manual_seed`, `torch.use_deterministic_algorithms(True)`, `CUBLAS_WORKSPACE_CONFIG=:4096:8` in einer Hilfsfunktion in `sov/device.py`; jedes Endmodell wird gespeichert, Vorhersagen samt Wahrscheinlichkeiten ebenfalls.
- **Akzeptanz:** 0 ungültige Antworten; Phi-4 und Ministral ≥ 29/30 gleich wie auf dem Mac (Qwen ebenso, wenn der Mac-Digest kopiert wurde, sonst nur berichtet); zweimaliges Training eines kleinen Testmodells ergibt identische Vorhersagen.
- **Aufwand:** 30 min Rechenzeit, 15 min für das Team.

### AP18 Präregistrierung und Methodenblatt TF2

- **Ziel:** Alle Regeln stehen fest, **bevor** ein neues Label entsteht; jeder kann nachlesen, wie TF2 gemessen wird.
- **Umsetzung:**
  - Abschnitt 6 dieses Plans als **D39** in `docs/entscheidungen.md` (mit Quellenspalte), AP17–AP24 in `plan.md`, Eintrag in `docs/ki_einsatz.md`.
  - **`docs/methode_tf2.md`** (neu): Definitionen G/U/S und „Grenzfall“; wie die 269 Tags ausgewählt und eingeordnet wurden (Prompt v3, Zwei-Drittel-Regel, Kreuztabelle, Liste T5); wie der Text-Weg funktioniert; die Tabelle aus Abschnitt 1.2 für alle Jahre; Grenzen jedes Wegs (Abschnitt 2). Textbausteine fürs Methodenkapitel.
  - **F28 (neu): Ablaufdiagramm TF2** mit Fallzahlen an jedem Schritt (wie Abschnitt 4, als PDF/PNG).
  - Sofort-Klarstellungen ohne neue Rechnung: in `UEBERBLICK.md` und `results/ergebnisse.md` F25 als Gegenprobe kennzeichnen (B1), „88 % richtig“ → „88 % Übereinstimmung mit dem Modellkonsens bei eindeutigen Fragen“ (B2), Erklärung zu Sonstige (B3), „bestätigt“ → „gestützt“ (B10).
- **Akzeptanz:** D39 hat ein Datum vor dem ersten Lauf von AP19; `methode_tf2.md` beantwortet: Wie wurden die Tags festgelegt? Wie viele Fragen sind G/U/S? Was ist ein Grenzfall?

### AP19 Neue Stichprobe und Einordnung durch das Modell-Panel

- **Ziel:** Genug eingeordnete Fragen für Training und eine echte Prüfmenge, auch für Sonstige und für die Jahre nach 2022.
- **Stichprobe** (`sov.sampling`, Seed `config.SEED + 200 + Jahr`, klassische Fragen, ohne die 630 bisher kodierten):

  | Menge | je Jahr | gesamt | Zweck |
  |---|---|---|---|
  | Trainingspool neu | 200 | 2.400 | Training, Kreuzvalidierung |
  | alte Trainingsfragen (`split == "train"`) | – | 450 | Training (auf dem PC neu eingeordnet) |
  | **Prüfmenge (gesperrt)** | 100, für 2022 und 2024 je 200 | 1.400 | einmalige Messung der Fehler, Korrektur |

  Die alte Testmenge (150 Fragen) bleibt **unberührt** (Regel 5). Erwartet: ≈ 140 Sonstige im Training, ≈ 70 in der Prüfmenge.
- **Einordnung:** Qwen, Phi-4 und Ministral mit Prompt `fragen_tags` **v1, unverändert** (Hash 2dfc55201c82; keine neue Kalibrierung, keine Prompt-Änderung). Ansicht wie bisher: Titel, Tags, Text, Code-Auszug; kein Jahr, kein Score.
- **Referenzlabel = Mehrheit der drei.** Dazu eine Spalte `sicherheit`: `3:0` (einstimmig), `2:1` (Grenzfall), `keine` (alle verschieden, ≈ 1–2 %; ohne Label, wird gezählt und berichtet). Das entspricht „Konsens von Qwen und Phi-4, bei Uneinigkeit entscheidet Ministral“. Ministral wird damit **dritte Kodierinstanz** statt Prüfinstanz.
- **Gültigkeit der Referenz** (die Prüfung muss von jemandem kommen, der nicht im Panel ist):
  - **Variante A (empfohlen, braucht das Einverständnis der Betreuerin, E1):** 200 Fragen aus der Prüfmenge (100 aus 2015–2022, 100 aus 2023–2026) ordnen beide Autor:innen blind und unabhängig nach demselben Leitfaden ein (Kodier-App, um die Anzeige der Tags erweitert), danach Klärung zu einem Konsens. Ergebnis: κ Mensch–Mensch, κ Mensch–Panel, Fehlerquote des Klassifikators gegen Menschen.
  - **Variante B (wenn D30 bleibt):** ein viertes Modell eines weiteren Entwicklers ordnet die gesamte Prüfmenge ein (gleicher Prompt, keine Anpassung); Auswahl nach K1–K7 aus `docs/modellwahl.md` vor dem Lauf. Kandidat: Gemma-4-Familie (Apache 2.0); auf dem PC liegt `gemma4:12b`, Herkunft, Lizenz und Lauffähigkeit vorher prüfen. Im Paper als „Übereinstimmung mit einem unabhängigen Modell“, nicht als Fehlerquote.
- **Ausgaben:** `coding/questions/tf2/llm_*.csv`, `coding/questions/tf2/panel.csv` (Code, Label, Sicherheit, Menge), `results/tf2_mixed/panel.md` (Verteilung je Modell und Jahr, Fleiss-κ, Krippendorffs α, Anteil Grenzfälle je Jahr, Mac/PC-Vergleich auf den 450 alten Fragen).
- **Laufzeit:** 4.250 Fragen × (0,60 + 0,74 + 0,94) s ≈ **2,7 h**; Variante B + ≈ 25 min. Ein Lauf über Nacht mit Puffer.

### AP20 Klassifikator trainieren, auswählen, einmal prüfen

- **Ziel:** Ein Klassifikator, der Titel, Text, Code **und Tags** liest, mit Wahrscheinlichkeiten, die stimmen.
- **Kandidaten** (fest, ohne Einstellungssuche außer C bei TF-IDF):
  1. TF-IDF + logistische Regression (Basislinie; C per Kreuzvalidierung wie bisher).
  2. SetFit mit `all-mpnet-base-v2` (Einstellungen wie D21), Mehrheitslabels.
  3. Feinabgestimmter Encoder `microsoft/deberta-v3-base` (Alternative: ModernBERT-base), 512 Token, 3 Epochen, Lernrate 2e-5, Batch 16, Gewichte gegen unausgeglichene Klassen; gelernt aus **weichen Labels** (Stimmenanteile des Panels, z. B. 2 × G + 1 × U → G 0,67 / U 0,33), damit das Modell Grenzfälle als unsicher lernt (Uma et al. 2021).
- **Auswahl nur per 5-facher Kreuzvalidierung auf dem Trainingspool** (Macro-F1 über G/U/S gegen die Mehrheitslabels). Bei Abstand < 0,01 das einfachere Modell. Die Wahl wird in der neuen Sperrdatei `results/tf2_mixed/testlaeufe.json` eingetragen, **bevor** die Prüfmenge geöffnet wird.
- **Kalibrierung:** Temperaturskalierung (Guo et al. 2017), gelernt auf den Kreuzvalidierungs-Vorhersagen. Schwelle „unsicher“: die 10 % Fragen mit der niedrigsten kalibrierten Wahrscheinlichkeit im Trainingspool (Vorschlag der Betreuerin, vorab festgelegt).
- **Ein Modell für alles:** Das gewählte Verfahren wird einmal auf dem **ganzen Trainingspool** trainiert und gespeichert. Genau dieses Modell wird geprüft (hier), auf alle Fragen angewendet (AP21) und korrigiert (AP22). Kein Nachtrainieren auf der Prüfmenge (B6).
- **Einmalige Prüfung** des gewählten Modells (und zum Vergleich jedes Kandidaten je einmal) auf der Prüfmenge. Berichtet wird:

  | Auswertung | warum |
  |---|---|
  | Macro-F1 G/U/S, F1 je Klasse, Genauigkeit, Konfusionsmatrix | Kriterium (Abschnitt 6) |
  | dasselbe getrennt für 2015–2022 und 2023–2026 | ändert sich die Fehlerquote? (B2) |
  | getrennt für `3:0` und `2:1` | Fehler bei eindeutigen Fragen und Grenzfällen |
  | getrennt nach Längen-Fünftel | Längeneffekt (B8) |
  | Fehler bei „sicher“ und „unsicher“ | funktioniert Weglassen? (B4) |
  | Kalibrierungsdiagramm | stimmen die Wahrscheinlichkeiten? |
  | Variante A: alles auch gegen Menschen | echte Fehlerquote |

- **Ausgaben:** `results/tf2_mixed/vergleich.csv`, `konfusion.json`, `fehler.md`, Modellkarte (Modell, Revision, Pakete, Seed, Gerät, Laufzeit), F29, T12.
- **Laufzeit:** Kreuzvalidierung aller Kandidaten ≈ 1,5–2 h (Hintergrund), Prüfung Minuten.

### AP21 Alle Fragen einordnen

- **Ziel:** Label **und** Wahrscheinlichkeiten für alle 1.291.695 klassischen Fragen.
- **Umsetzung:** wie `scripts/19_text_all.py` (jahresweise, fortsetzbar), mit dem gespeicherten Modell aus AP20 (trainiert auf dem Trainingspool, nie auf der Prüfmenge, sonst wäre die Korrektur verzerrt). Speichern: `data/interim/tf2_mixed/<jahr>.parquet` mit `label, p_G, p_U, p_S, unsicher`.
- **Akzeptanz:** zweite Vorhersage mit dem gespeicherten Modell auf 10.000 Fragen identisch; Summe je Jahr = Fragen je Jahr.
- **Laufzeit:** ≈ 1–3 h auf der GPU (vorher an 2.000 Fragen messen).

### AP22 Zählen und korrigieren

- **Ziel:** Anzahl und Anteil G/U/S je Jahr, gezählt und fehlerkorrigiert, mit 95-%-Intervall.
- **Hauptkorrektur: Prediction-Powered Inference** (Angelopoulos et al. 2023), einfach gesagt: *gezählter Anteil + mittlerer Fehler in der Prüfmenge desselben Zeitraums*.
  - Anteil Kategorie c im Jahr t = (gezählter Anteil c im Jahr t) + (Anteil c laut Panel − Anteil c laut Klassifikator) in der Prüfmenge des Zeitraums.
  - Zeiträume: 2015–2022, 2023–2024, 2025–2026; innerhalb eines Zeitraums nach Fragen je Jahr gewichtet.
  - Intervall: Bootstrap über die Prüffragen (2.000 Wiederholungen, Seed). Erwartete Breite ≈ ±2–3 Pp. (2015–2022) und ≈ ±4 Pp. (2023–2024).
  - Vorteil gegenüber Forman: keine Annahme, dass die Fehler in allen Jahren gleich sind.
- **Gegenproben:** Korrektur je einzelnem Jahr; Forman (2008) mit Konfusionsmatrix je Zeitraum (Vergleich mit bisher).
- **Kennzahlen wie D34:** Fragen je Kategorie absolut, Anteil an allen Fragen, Veränderung 2022 → 2024 in % je Kategorie, Differenz U − G in Pp. (mit Intervall), Placebo 2019 → 2021, Trendfortschreibung 2015–2022 für den U-Anteil (wie AP08).
- **Code:** `src/sov/quantify.py` als reine Funktionen mit Tests an Hand-Beispielen (`tests/test_quantify.py`).
- **Ausgaben:** `data/processed/tf2_counts.csv` (lange Form `year, population, metric, value`), `results/tf2_mixed/bericht.md`, Einträge in `results/kennzahlen.json` (`tf2.haupt.*`).

### AP23 Zerlegung und Gegenproben

- **Zerlegung zwischen/innerhalb der Tags** (Kitagawa 1955): Veränderung des U-Anteils 2022 → 2024 = Teil durch Verschiebung zwischen Tags („mehr Fragen in Tags, die schon immer umgebungslastig waren“) + Teil innerhalb der Tags („in denselben Tags werden Fragen umgebungslastiger“). Jede Frage zählt zu gleichen Teilen für jeden ihrer Kandidaten-Tags; Fragen ohne Kandidaten-Tag bilden eine eigene Gruppe. Dasselbe für das Placebo 2019 → 2021. Dazu U-Anteil 2022 und 2024 für die 20 häufigsten Tags (F30). Code `src/sov/decompose.py`, Test: Hand-Beispiel, beide Teile addieren sich exakt zur Gesamtänderung.
- **Längen-Standardisierung:** dieselbe Rechnung mit Längen-Fünfteln statt Tags (B8).
- **Weglassen der unsicheren 10 %** (Vorschlag der Betreuerin): Anteile nur unter den „sicheren“ Fragen; dazu je Jahr der Anteil „unsicher“ und die Grenzen „alle unsicheren wären G“ bzw. „… wären U“. Nur gültig, wenn AP20 zeigt, dass die unsicheren Fragen tatsächlich mehr Fehler enthalten.
- **Weitere Gegenproben:** nur Score ≥ 1; ohne Fragen mit KI-Tag oder KI-Erwähnung (D37-Wortliste); Tag-Weg (AP07, unverändert); Text-Weg (AP10, unverändert); alter Mixed-Lauf (D35, unverändert).
- **Ausgaben:** `data/processed/tf2_zerlegung.csv`, T13, F30, Abschnitt „Gegenproben“ in `results/tf2_mixed/bericht.md`.

### AP24 Abbildungen, Tabellen, Texte

- **F25 neu:** Hauptmessung – oben Fragen je Kategorie (gezählt, gestapelt), unten Anteil in % mit korrigiertem Wert und Intervall als Strich; 2025/2026 heller. „Unsicher“ als schraffierter Teil nur, wenn E3 so entschieden.
- **F26/F27 angepasst:** Hauptmessung zuerst, dann Gegenproben (Text, Tags).
- **F28** Ablaufdiagramm (AP18), **F29** Abweichung je Zeitraum und je Grenzfall, **F30** Zerlegung.
- **Tabellen:** T6/T7c aktualisieren; neu T11 (Panel: Verteilung, Übereinstimmung, Prüfung), T12 (Fehler des Klassifikators), T13 (Zerlegung).
- **Texte:** `results/ergebnisse.md`, `UEBERBLICK.md`, `plan.md` (Status, Diagrammkatalog), `docs/ki_einsatz.md`, `AUFGABEN_TEAM.md`. Keine Ursachenbehauptungen (Regel 8).
- **Akzeptanz:** jede Abbildung angesehen (keine Überlappungen); jede Zahl im Text stammt aus `kennzahlen.json`; nur eine Messung heißt „Hauptmessung“.

---

## 6 Regeln, vorab festgelegt (Entwurf für D39)

1. **Neue Runde nach bekanntem Misserfolg, offen benannt.** D35 hat das Kriterium verfehlt. Ursache war eine zu kleine Testmenge (3 Sonstige-Fragen), nicht das Verfahren; die Betreuerin bevorzugt diesen Weg. Dies ist die **letzte Runde** für TF2; das Ergebnis wird berichtet, wie es ausfällt. D35 und AP10 bleiben unverändert dokumentiert.
2. **Prompt `fragen_tags` v1 unverändert**, keine Kalibrierung, keine neuen Kategorien.
3. **Referenz = Mehrheit von Qwen, Phi-4, Ministral**; Fragen ohne Mehrheit ohne Label, gezählt.
4. **Mengen und Seeds** wie AP19; die alte Testmenge wird nicht berührt; neue Sperrdatei.
5. **Kandidaten, Einstellungen, Auswahl per Kreuzvalidierung, Kalibrierung, Schwelle „unsicher“** wie AP20; jeder Kandidat genau einmal auf der Prüfmenge.
6. **Kriterien:**
   - (a) Referenz gültig: Variante A κ(Menschen-Konsens, Panel) ≥ 0,61; Variante B κ(viertes Modell, Panel) ≥ 0,61, jeweils auf allen Prüffragen mit Mehrheit (auch Grenzfälle, strenger als D30).
   - (b) Klassifikator: Macro-F1 über G/U/S ≥ 0,70 auf der Prüfmenge (Kriterium aus dem Exposé, jetzt mit ≈ 70 S-Fragen messbar).
   - Nur berichtet, kein Kriterium: Übereinstimmung der Panel-Modelle (Fleiss-κ, α), Fehler je Zeitraum.
7. **Rollen:** (a) und (b) erfüllt → **Mixed (D39) ist Hauptmessung für TF2**, Text (AP10) und Tags (AP07) sind Gegenproben. Sonst → keine Hauptmessung: alle drei Wege nebeneinander, Aussagen nur, wo alle in dieselbe Richtung zeigen; im Paper offen benannt. (Ersetzt die Rückfallregel aus D35, „Tag-Gruppen bleiben Hauptmessung“, wegen der neuen Befunde B7.)
8. **Korrektur je Zeitraum** (PPI) als Hauptkorrektur; gezählte Werte werden immer daneben gezeigt.
9. **Keine Ursachenbehauptung**; „Abweichung vom Modellpanel“ heißt nie „Fehler“, außer gegen Menschen (Variante A).

---

## 7 Wie viele Fragen sind falsch eingeordnet? (direkte Antwort)

**Was man heute sagen kann** (ohne neue Läufe, gegen das Urteil der Sprachmodelle):

| Fragen | Anteil an allen | Abweichung des Klassifikators |
|---|---|---|
| eindeutig (Qwen = Phi-4) | 76–80 % | ≈ 11–12 % |
| Grenzfall (Qwen ≠ Phi-4) | 20–24 %, nach 2022 mehr | ≈ 32–43 % |
| **alle (grob)** | 100 % | **≈ 17 %**, also etwa jede sechste |

Gegen menschliche Urteile weiß das heute niemand (D30).

**Was der neue Aufbau liefert:** die Abweichung auf 1.400 zufälligen Prüffragen, getrennt nach Zeitraum, Grenzfall, Länge und Sicherheit; mit Variante A auch gegen Menschen. Das ist die Zahl, die ins Paper gehört.

**Zum Vorschlag „die falschen 10 % weglassen“:**
- Welche Fragen falsch sind, weiß man nur in der Prüfmenge. Für die übrigen 1,29 Mio. kann man nur die Fragen weglassen, bei denen das Modell **unsicher** ist. Das geht erst mit kalibrierten Wahrscheinlichkeiten (B4, AP20).
- Weglassen verändert die Grundgesamtheit. Weil es nach 2022 mehr Grenzfälle gibt, würden nach 2022 mehr Fragen wegfallen. Deshalb nur als Gegenprobe mit Grenzen (AP23), nicht als Hauptmessung.
- Besser als Weglassen ist das **Korrigieren** (AP22): Die Fehler gleichen sich teilweise aus (G → U und U → G), und die Korrektur rechnet den Rest heraus, mit Intervall.

---

## 8 Aufwand und Zeitplan

| Schritt | Rechenzeit (PC) | Arbeit Team | Wann |
|---|---|---|---|
| AP17 Umgebung, Wiedergabe | 30 min | 15 min | 03.12. |
| AP18 Präregistrierung, Methodenblatt, Klarstellungen | – | 1 h lesen und freigeben | 03.–04.12. |
| E1 mit der Betreuerin klären | – | kurze Mail | 03.12. |
| AP19 Panel (4.250 Fragen × 3 Modelle) | ≈ 3 h (über Nacht) | Variante A: 2–2,5 h je Person + 30 min Klärung | 04.–07.12. |
| AP20 Training, Auswahl, Prüfung | ≈ 2 h | – | 08.–09.12. |
| AP21 alle Fragen | ≈ 1–3 h (über Nacht) | – | 09.12. |
| AP22 Zählen und Korrektur | Minuten | – | 10.12. |
| AP23 Zerlegung, Gegenproben | Minuten | – | 10.–11.12. |
| AP24 Abbildungen, Tabellen, Texte | Minuten | 1–2 h Durchsicht | 11.–14.12. |
| Puffer | | | bis 21.12. |

Das passt in den Zeitplan aus `plan.md` Abschnitt 10 (07.–21.12. Puffer und Gegenproben, Paper ab Januar).

---

## 9 Offene Entscheidungen

| Nr. | Frage | Empfehlung |
|---|---|---|
| **E1** | Dürfen die Autor:innen 200 Fragen blind einordnen (Variante A)? Das ändert D30. | **Ja.** Nur so lässt sich „wie viel Prozent falsch“ beantworten; alle Leitfäden zur LLM-Annotation verlangen das (Pangakis et al. 2023; Törnberg 2024), und die direkt vergleichbare Studie hat es (Han et al. 2026). |
| **E2** | Ist eine neue, letzte Runde für TF2 in Ordnung (Abschnitt 6.1)? | Ja, mit offener Begründung im Paper. |
| **E3** | „Unsicher“ in der Hauptabbildung zeigen oder nur im Anhang? | Anhang; Hauptabbildung bleibt bei G/U/S. |
| **E4** | Ollama-Einstellungen: Variablen entfernen oder eigener Projekt-Server? | Eigener Projekt-Server (andere Modelle bleiben unberührt). |
| **E5** | Encoder in AP20: DeBERTa-v3-base oder ModernBERT-base? | DeBERTa-v3-base (bekannte Familie im Projekt); ModernBERT kennt mehr Code, ist aber neu. Vor dem Lauf festlegen. |

---

## 10 Risiken

| Risiko | Wirkung | Gegenmaßnahme |
|---|---|---|
| Phi-4 läuft auch mit Standardeinstellungen nicht stabil | Panel unvollständig | vorher an 30 Fragen testen (AP17); notfalls Phi-4 auf dem Mac, alle anderen Labels dann auch dort |
| Kriterium (b) wird wieder verfehlt | keine Hauptmessung | Regel 6.7: drei Wege nebeneinander, offen benannt; keine weitere Runde |
| Fehlerquote nach 2022 deutlich höher | Trend teilweise Messartefakt | Korrektur je Zeitraum (AP22) und Bericht je Zeitraum (AP20) zeigen genau das |
| Grenzfälle sind auch für Menschen unklar (κ Mensch–Mensch niedrig) | „wahres Label“ unscharf | ehrlich berichten; Anteile mit Intervall; Gegenprobe nur eindeutige Fragen |
| Modelle teilen Verzerrungen | Panel systematisch schief | Variante A; sonst viertes Modell; als Grenze nennen |
| Mehr Freiheitsgrade durch die neue Runde | Vorwurf der Ergebnissuche | alle Regeln vor dem Lauf in D39; Ergebnis wird so berichtet, wie es ausfällt |
| Prüfmenge 2025/2026 klein in der Grundgesamtheit | breite Intervalle | wie bisher nur Bestätigung |

---

## 11 Quellen (neu in diesem Plan)

○ = vor dem Zitieren am Original prüfen (Konvention aus `docs/entscheidungen.md`). Bereits geprüfte Quellen (✔) siehe `docs/feedback_abgleich.md`.

- Angelopoulos, A. N., Bates, S., Fannjiang, C., Jordan, M. I. & Zrnic, T. (2023). Prediction-powered inference. *Science*, 382(6671), 669–674. ○ – Korrektur gezählter Anteile mit einer kleinen gelabelten Stichprobe, gültige Intervalle.
- Egami, N., Hinck, M., Stewart, B. M. & Wei, H. (2023). Using imperfect surrogates for downstream inference: Design-based supervised learning for social science applications of large language models. *NeurIPS 2023*. ○ – dasselbe Prinzip speziell für LLM-Annotationen in den Sozialwissenschaften.
- Forman, G. (2008). Quantifying counts and costs via classification. *Data Mining and Knowledge Discovery*, 17(2). ✔ – bisherige Korrektur, bleibt Gegenprobe.
- González, P., Castaño, A., Chawla, N. V. & del Coz, J. J. (2017). A review on quantification learning. *ACM Computing Surveys*, 50(5). ○ – Überblick: Anteile schätzen statt einzelne Fragen.
- Cawley, G. C. & Talbot, N. L. C. (2010). On over-fitting in model selection and subsequent selection bias in performance evaluation. *JMLR*, 11. ○ – Auswahl auf der Testmenge überschätzt die Güte.
- Guo, C., Pleiss, G., Sun, Y. & Weinberger, K. Q. (2017). On calibration of modern neural networks. *ICML*. ○ – Temperaturskalierung.
- Chow, C. K. (1970). On optimum recognition error and reject tradeoff. *IEEE Transactions on Information Theory*, 16(1). ○ – Weglassen unsicherer Fälle.
- Uma, A., Fornaciari, T., Hovy, D., Paun, S., Plank, B. & Poesio, M. (2021). Learning from disagreement: A survey. *JAIR*, 72. ○ – weiche Labels aus mehreren Kodierenden.
- Kitagawa, E. M. (1955). Components of a difference between two rates. *JASA*, 50(272). ○ – Zerlegung in Zusammensetzung und Veränderung innerhalb.
- Feinstein, A. R. & Cicchetti, D. V. (1990). High agreement but low kappa: I. The problems of two paradoxes. *Journal of Clinical Epidemiology*, 43(6). ○ – Kappa-Paradox.
- Gwet, K. L. (2008). Computing inter-rater reliability and its variance in the presence of high agreement. *British Journal of Mathematical and Statistical Psychology*, 61(1). ○ – AC1.
- He, P., Gao, J. & Chen, W. (2023). DeBERTaV3. *ICLR 2023*. ○ – Encoder für AP20.
- Pangakis et al. (2023) ✔, Törnberg (2024) ✔, Han et al. (2026) ✔, Tunstall et al. (2022) ✔, Burtch et al. (2024) ✔, del Rio-Chanona et al. (2024) ✔ – siehe `docs/feedback_abgleich.md`.
