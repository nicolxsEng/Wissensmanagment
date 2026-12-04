# Umsetzungsplan: Sichtbares Wissen auf Stack Overflow vor und nach ChatGPT

*Stand: 15.11.2026, ergänzt 03.12.2026 (TF2 neu: AP17–AP24, D39) · Grundlage: Exposé Variante B (Engelmann, Jetullahu), Projektstand vom 14.11.2026, Rohdaten in `../Datentest`*

Dieses Dokument ist der Fahrplan für das Datenprojekt. Es legt fest, **was** berechnet wird, **wie** es definiert ist, **welche Diagramme und Tabellen** entstehen und **in welcher Reihenfolge** gearbeitet wird. Jedes Arbeitspaket (AP) ist so beschrieben, dass Claude Code es direkt umsetzen kann:

```text
/ap AP01
```

(Der Befehl liegt in `.claude/commands/ap.md`. Er liest dieses Dokument, `CLAUDE.md` und das genannte AP, setzt es um und prüft die Akzeptanzkriterien.)

---

## Inhalt

1. Kurzfassung
2. Was wir machen und was bewusst nicht
3. Technische Entscheidungen (Werkzeuge, Diagramme)
4. Projektstruktur und Datenfluss
5. Definitionen (verbindlich)
6. Arbeitspakete AP00–AP27 (AP17–AP24: TF2 neu, D39; AP25–AP27: TF3 neu, D43)
7. Diagrammkatalog
8. Tabellenkatalog
9. Evaluation (Abgleich mit Exposé Abschnitt 6)
10. Zeitplan
11. Präzisierungen und Abweichungen gegenüber dem Exposé
12. Risiken und Gegenmaßnahmen
13. Offene Entscheidungen fürs Team
14. Zuordnung zur Gliederung des Papers
15. Statusübersicht

---

## 0 Forschungsfrage (Stand 29.11.2026)

> Wie haben sich Umfang, Antwortverhalten und Inhalte der Fragen auf Stack Overflow im langfristigen Verlauf vor ChatGPT und in den Jahren danach verändert, insbesondere der Anteil von Grundlagen- und Umgebungsfragen?

Der hintere Teil des Exposés („… und was bedeutet das für die Sichtbarkeit von Wissen im Sinne von Leonardi (2014)?“) ist auf Rat der Betreuerin **gestrichen**: Die Daten erlauben keine Langzeitanalyse einzelner Personen. Folgen (D34): AP14 nur noch als Teil des Antwortverhaltens (Zahl der Antwortenden), keine Expert:innen-, Konzentrations- oder Kontinuitätskennzahlen im Paper, F23 entfällt. Zugleich (Feedback zur Darstellung): Gruppenvergleich in absoluten Zahlen, echten Anteilen und Veränderung in % statt Index 2022 = 100; keine Log-Skalen in den Hauptabbildungen. Abgleich mit dem Feedback: `docs/feedback_abgleich.md`.

## 1 Kurzfassung

- **Daten:** 19 Oktober-Monate (2008–2026), 2.013.828 Fragen, 3.025.782 Antworten, bereits vollständig geladen in `../Datentest/<Jahr>/*.jsonl.gz`.
- **Schritt 1:** Rohdaten einmal in Parquet-Tabellen umwandeln, mit allen abgeleiteten Feldern (7-Tage-Fenster, Textlänge ohne Code, neue Fragetypen). Danach laufen alle Analysen in Sekunden.
- **TF1:** Kennzahlen je Oktober, Abweichung vom Trend 2015–2022 (unterbrochene Zeitreihe), Gegenprobe Score ≥ 1.
- **TF2:** Blinde Einordnung der 269 Tags (272 abzüglich 3 Synonyme, D15) durch beide, Cohens Kappa, Fragen je Gruppe absolut und als Anteil, Veränderung in % (früher Gruppenindex 2022 = 100, D34), Permutationstest mit 10.000 Zufallsgruppen, Weglassen einzelner Tags, Placebo-Test. Dazu 600 von Hand kodierte Fragen, ein automatisches Verfahren (Macro-F1 ≥ 0,70) und dessen Anwendung auf 2.000 Fragen je Jahr.
- **TF3:** Textlänge, KI-Tags, Themenanalyse der Titel (BERTopic gegen NMF, Auswahl nach Probelauf).
- **Antwortende (AP14):** Zahl der Konten mit mindestens einer Antwort je Oktober, gesamt und je Gruppe, als Teil des Antwortverhaltens (seit D34 ohne Leonardi-Deutung).
- **Nur lokale Modelle:** Alle Modelle laufen auf dem eigenen Rechner. Es gibt keine Cloud-Sprachmodelle, keine API-Kosten, und kein Fragetext verlässt den Rechner.
- **Ergebnis:** etwa 20 Abbildungen und 10 Tabellen, die `make figures tables` jederzeit neu erzeugt, dazu `results/kennzahlen.json` mit allen Zahlen fürs Paper.

---

## 2 Was wir machen und was bewusst nicht

| Machen wir | Machen wir nicht (und warum) |
|---|---|
| Beschreiben, wie sich Umfang, Antwortverhalten und Inhalte verändert haben | Keine Ursache nachweisen. Die Arbeit ist beschreibend (Exposé Abschnitt 2 und 7). |
| Abweichung vom Trend vor ChatGPT zeigen (unterbrochene Zeitreihe) | Keine Signifikanztests als Hauptaussage. Bei 2 Mio. Fragen ist fast alles signifikant, deshalb Veränderungen und Effektstärken. |
| Grundlagen- gegen Umgebungsfragen, blind gebildet und gegengeprüft | Keine Schwierigkeitsstufen. Das machen Han et al. (2026) schon. |
| Themen der Titel vor und nach ChatGPT | Keine Prüfung, welche Antwort eine KI gegeben hätte. Das war im Projektstand eine Idee, gehört aber nicht zu den Teilfragen und kostet viel. |
| Ein Monat je Jahr (Oktober), voll ausgezählt | Keine Monatsreihen. Die Daten liegen nur für Oktober vor. |
| Antwortende je Oktober und Gruppe (AP14) als Teil des Antwortverhaltens; optional KI-Erwähnungen im Fragetext (AP15) | Keine Daten aus Unternehmen, keine Befragung, keine Verfolgung einzelner Personen über Jahre (deshalb kein Leonardi-Teil mehr, D34). |
| Nur lokale Modelle: TF-IDF, SetFit, Zero-Shot-Modell, BERTopic, NMF | Keine Cloud-Sprachmodelle (OpenAI, Anthropic usw.): keine Kosten, keine Weitergabe der Texte, Ergebnisse mit fester Modellversion wiederholbar |

---

## 3 Technische Entscheidungen

### 3.1 Jupyter oder etwas anderes?

**Entscheidung: Analyse-Code als Python-Module und Skripte, Erkunden in marimo-Notebooks, alle Paper-Abbildungen per Skript.**

| Option | Vorteil | Nachteil | Einsatz hier |
|---|---|---|---|
| **Python-Module + Skripte + Makefile** | reproduzierbar, testbar, eine Änderung an einer Definition wirkt überall; Claude Code kann alles direkt lesen, ändern und ausführen | weniger „Spielwiese“ | **Hauptweg** für Datenaufbereitung, Kennzahlen, Statistik und alle Abbildungen fürs Paper |
| **marimo** | Notebooks sind normale `.py`-Dateien (gut für Git und Claude Code), reaktiv (keine veralteten Zellen), als Skript ausführbar, Export nach HTML, einfache Bedienelemente | neu zu lernen (ähnlich wie Jupyter) | **Erkunden**, Zwischenstände anschauen, Kodier-Oberfläche für die 600 Fragen |
| Jupyter (.ipynb) | aus der Bachelorarbeit bekannt | JSON-Format mit Ausgaben, schwer zu vergleichen und für Claude Code umständlich zu bearbeiten, versteckter Zellzustand | weiter möglich, aber nicht für Code, auf dem Ergebnisse beruhen |
| Quarto | Paper und Code in einem Dokument | zusätzliches Werkzeug, Format des Papers noch offen | nicht nötig |

Merksatz: **Was ins Paper kommt, entsteht durch ein Skript. Notebooks dienen nur zum Anschauen.**

### 3.2 Bibliotheken

| Zweck | Wahl | Begründung |
|---|---|---|
| Umgebung | `uv` (bereits installiert), Python 3.12 | schnelle, reproduzierbare Installation; 3.12 wegen PyTorch/BERTopic |
| Datentabellen | **Polars** + Parquet | 2 Mio. Zeilen in Sekunden, wenig Arbeitsspeicher (24 GB reichen locker) |
| HTML-Bereinigung | `selectolax` | schnell genug für 2 Mio. Fragetexte |
| Statistik | `statsmodels`, `scipy`, `scikit-learn` | unterbrochene Zeitreihe, Kappa, F1, Konfidenzintervalle |
| Diagramme | **matplotlib** mit eigenem Stil (`src/sov/plotting/style.py`) | volle Kontrolle für druckfähige Abbildungen, Vektor-PDF für Word und LaTeX |
| Themenanalyse | `bertopic`, `sentence-transformers` (optionale Gruppe `topics`) | etabliertes Verfahren, läuft auf dem M4 |
| Klassifikation | `scikit-learn` (Basislinie), `setfit` und ein Zero-Shot-Modell über `transformers` (Gruppe `ml`) | die drei Kandidaten aus AP10 |
| Modelle | alle lokal; Gewichte werden einmal von Hugging Face geladen, Name und Revision stehen in `config.py`; Rechnen auf der GPU (Apple `mps` oder NVIDIA `cuda`, D38) | wiederholbar, kostenlos, Texte verlassen den Rechner nicht |
| Tests und Stil | `pytest`, `ruff` | Definitionen absichern |

### 3.3 Diagramme: einheitliche Regeln

- Ausgabe jeder Abbildung als **PDF (Vektor) und PNG (300 dpi)** in `figures/`, Dateiname = ID aus dem Diagrammkatalog, z. B. `F08_gruppen.pdf`.
- **Farben nach Bedeutung, immer gleich:** Grundlagen = Blau `#2a78d6`, Umgebung = Orange `#eb6834`, Sonstige/keine Gruppe = Grau `#898781`, Gesamt = Schwarz `#0b0b0b`, Trend-Fortschreibung = Grau gestrichelt mit hellem Band. Diese drei Farben sind auch bei Farbsehschwäche unterscheidbar (geprüft mit dem Palettenvalidator der dataviz-Vorgaben).
- **ChatGPT-Markierung** in jedem Zeitverlauf: senkrechte gestrichelte Linie zwischen 2022 und 2023, Beschriftung „ChatGPT“. Jahre 2025/2026 heller oder hohl markiert („nur Bestätigung“, kleine Fallzahlen).
- **Kein Titel im Bild** (der steht in der Bildunterschrift im Paper), Achsen auf Deutsch, Dezimalkomma, Tausenderpunkt.
- **Eine y-Achse** je Diagramm. Zwei Größen mit verschiedenen Skalen kommen in zwei Felder (Small Multiples). **Seit D34:** zeigen, was tatsächlich passiert – absolute Zahlen und echte Anteile, lineare Achsen; keine Indexierung (2022 = 100) und keine Log-Skalen in Hauptabbildungen; Vergleiche als Veränderung in % bzw. Prozentpunkten.
- Linien direkt beschriften statt Legendenkasten, wo es bei ≤ 4 Linien passt.
- Breiten: ganze Seite 16 cm, halbe Seite 7,8 cm (Konstanten in `style.py`).

---

## 4 Projektstruktur und Datenfluss

```text
Wissensmanagment/                (GitHub-Repo, liegt neben ../Datentest)
├── plan.md                     dieser Plan
├── CLAUDE.md                   Regeln für Claude Code
├── README.md                   Einrichtung und Befehle
├── pyproject.toml              Abhängigkeiten (uv)
├── Makefile                    Pipeline: make data, make metrics, … make figures
├── .claude/commands/ap.md      /ap APxx setzt ein Arbeitspaket um
├── config/ai_tags.txt          die 26 KI-Tags (Exposé 5.1)
├── docs/
│   ├── datenmodell.md          Spalten der Parquet-Tabellen
│   ├── entscheidungen.md       Entscheidungsprotokoll (fürs Methodenkapitel)
│   ├── kodierleitfaden_tags.md Entwurf
│   └── kodierleitfaden_fragen.md Entwurf
├── src/sov/                    Python-Paket (sov = "Stack Overflow Visibility")
│   ├── config.py               alle Konstanten und Pfade
│   ├── io.py                   Laden der Rohdaten und Parquet-Tabellen
│   ├── text.py                 HTML → Text, Code entfernen, Längen
│   ├── metrics.py              Kennzahlen TF1/TF3
│   ├── its.py                  unterbrochene Zeitreihe
│   ├── groups.py               Gruppenindex, Permutation, Weglassen, Placebo
│   ├── agreement.py            Kappa, F1, Konfusionsmatrix
│   ├── sampling.py             Stichproben mit festem Seed
│   ├── answerers.py            sichtbare Antwortende (AP14)
│   ├── classify/               Basislinie, SetFit, Zero-Shot
│   ├── topics/                 BERTopic, NMF
│   ├── figures/                eine Funktion je Abbildung
│   └── plotting/style.py       Stil, Farben, Speichern
├── scripts/                    nummerierte Einstiegspunkte (rufen src/sov auf)
├── notebooks/                  marimo-Notebooks (nur Erkunden + Kodier-App)
├── coding/                     Kodierbögen (füllen nur Menschen aus)
│   ├── tags/
│   ├── questions/
│   └── topics/
├── data/                       (nicht versionieren)
│   ├── interim/                questions.parquet, answers.parquet, texts.parquet
│   └── processed/              Kennzahlen als CSV
├── results/                    kennzahlen.json, Modellkarten, Logs
├── figures/                    F01 … F23 als PDF + PNG
├── tables/                     T1 … T8 als CSV, Markdown, LaTeX
└── tests/
```

**Datenfluss:**

```text
../Datentest/<Jahr>/*.jsonl.gz
   │  AP01 build_dataset
   ▼
data/interim/{questions,answers,texts}.parquet
   ├─ AP02 metrics ─────────► data/processed/metrics_yearly.csv ─┐
   ├─ AP03 tag_audit ───────► tags_candidates.csv, tag_wiki.csv │
   │     AP04 coding_sheets ► coding/tags/*.csv  (Menschen kodieren)
   │     AP05 agreement ────► groups.json, kappa ───────────────┤
   ├─ AP06 samples ─────────► coding/questions/*.csv (Menschen) │
   ├─ AP07 group_compare ───► group_index.csv, permutation.csv ─┤
   ├─ AP08 its ─────────────► its_fit.csv, its_segmented.csv ──┤
   ├─ AP10 classify ────────► classified_sample.parquet ────────┤
   ├─ AP11 topics ──────────► topics.parquet, topic_shares.csv ─┤
   ├─ AP12 checks ──────────► checks.md                         │
   └─ AP14 answerers ───────► answerers_yearly.csv ─────────────┤
                                                                ▼
                               AP13 figures + tables → figures/, tables/, results/kennzahlen.json
```

---

## 5 Definitionen (verbindlich)

Alle Konstanten stehen in `src/sov/config.py`. Änderungen an einer Definition werden in `docs/entscheidungen.md` protokolliert.

### 5.1 Grundgesamtheit

- **Jahr** = Oktober des Jahres, 1.10. 00:00 bis 31.10. 23:59:59 UTC, nach `creation_date` der Frage.
- **Neue Fragetypen** (seit Oktober 2025): Frage trägt den Tag `advice` oder `best-practices` **und** wurde ab 1.10.2025 gestellt. Vorher kommen beide Tags nur vereinzelt als normale Tags vor (13 Fragen 2008–2020, bleiben klassisch); 2025: 41 Fragen (alle ab 21.10.2025), 2026: 67. Sie werden in allen TF1-Kennzahlen zum Antwortverhalten **ausgeschlossen** und getrennt berichtet. Bei der Zahl der Fragen wird beides gezeigt (gesamt und davon neue Typen).
- **Klassische Fragen** = alle anderen. Das ist die Grundgesamtheit für TF1-Antwortverhalten, TF2 und TF3.
- **Gegenprobe Score ≥ 1:** dieselben Kennzahlen nur für Fragen mit heutigem `score ≥ 1`.

### 5.2 Antwortfenster

- **Antwort im Fenster** = Antwort mit `0 ≤ creation_date(Antwort) − creation_date(Frage) ≤ 7 × 24 h`.
- Antworten mit negativem Abstand (bei zusammengelegten Fragen möglich) zählen nie und werden im Datenprotokoll gezählt.
- Alle Antwortkennzahlen nutzen nur das Fenster, nie `answer_count` (das ist der heutige Wert).

### 5.3 Kennzahlen TF1 und TF3

| ID | Kennzahl | Definition | Grundgesamtheit |
|---|---|---|---|
| K1 | Fragen | Anzahl Fragen je Oktober (zusätzlich: davon neue Typen) | alle |
| K2 | Antworten je Frage | Mittelwert und Median der Antworten im Fenster | klassisch |
| K3 | Unbeantwortet | Anteil Fragen ohne Antwort im Fenster | klassisch |
| K4 | Zeit bis zur ersten Antwort | Median in Stunden über Fragen mit Antwort im Fenster | klassisch, beantwortet |
| K5 | Antwort in 24 h | Anteil aller Fragen mit erster Antwort innerhalb 24 h | klassisch |
| K6 | Akzeptierte Antwort | Anteil Fragen, deren akzeptierte Antwort im Fenster geschrieben wurde | klassisch |
| K7 | Gruppenanteil | Anteil Fragen mit ≥ 1 Tag der Gruppe; Index = Anteil / Anteil 2022 × 100 | klassisch |
| K8 | Textlänge | Median der Zeichen im Fragetext ohne Codeblöcke (`<pre>` entfernt, Inline-`<code>` bleibt Text, Leerraum zusammengefasst) | klassisch |
| K9 | KI-Bezug | Anteil Fragen mit ≥ 1 der 26 KI-Tags (`config/ai_tags.txt`) | klassisch |

Zusätzlich für Abbildungen und Gegenproben (ohne eigene Teilfrage): Anteil Fragen mit Codeblock, Anteil geschlossener Fragen, Gründe für Schließung.

### 5.4 Effektstärken

- Zählungen und Mediane: **Veränderung in Prozent** (2022 → 2024, 2022 → 2025, 2022 → 2026).
- Anteile: zusätzlich **Cohens h** zwischen 2022 und dem Vergleichsjahr.
- Abweichung vom Trend: **beobachtet / erwartet − 1** in Prozent, mit 95-%-Vorhersageintervall der Fortschreibung.
- Gruppenvergleich (seit D34): **Fragen je Gruppe absolut**, **Veränderung in %** je Gruppe und deren **Differenz in Prozentpunkten** (Umgebung − Grundlagen); dazu die Anteile an allen Fragen. Die Differenz ist mathematisch der frühere Index-Abstand × N 2024 / N 2022 (Permutationstest unverändert). Früher: Abstand der Indexwerte und Verhältnis der Behaltensquoten.

### 5.5 Unterbrochene Zeitreihe (Bernal et al. 2017)

Für jede TF1-Kennzahl und jeden Gruppenanteil, Jahre als Zeitpunkte t:

1. **Hauptauswertung (Fortschreibung):** lineares Modell auf 2015–2022 (8 Punkte). Für Zählungen und Wartezeiten auf der Log-Skala, für Anteile auf der Logit-Skala. Fortschreibung auf 2023–2026 mit 95-%-Vorhersageintervall. Berichtet wird die Abweichung beobachtet/erwartet je Jahr.
2. **Ergänzung (segmentierte Regression):** `y = β0 + β1·t + β2·nach + β3·(Jahr − 2023)·nach` mit t = Jahr − 2022 über 2015–2026, berichtet werden β2 (Niveausprung im Jahr 2023) und β3 (Steigungsänderung) beschreibend mit Konfidenzintervall. Hinweis im Paper: nur 12 Punkte, Autokorrelation nicht modellierbar, deshalb nur beschreibend.
3. 2024 ist Hauptvergleichsjahr; 2025/2026 werden gezeigt, aber als Bestätigung markiert.

### 5.6 Gruppen (TF2)

- **Synonyme zusammengeführt (D15):** Vor jeder Tag-Auswertung werden alle Synonym-Tags auf ihren Haupt-Tag abgebildet (`load_questions()` macht das standardmäßig).
- Kandidaten: alle Tags mit ≥ 150 klassischen Fragen im Oktober 2022 nach dem Zusammenführen: **269** (mit rohen Tags 272, wie im Exposé).
- Gruppe Grundlagen (G) bzw. Umgebung (U) = Tags, die **beide** Kodierenden gleich als G bzw. U einordnen. Alles andere: keine Gruppe.
- Eine Frage zählt zu einer Gruppe, wenn sie ≥ 1 Tag der Gruppe hat. Fragen mit Tags aus beiden Gruppen zählen in beiden (Anteil wird berichtet). Gegenprobe: nur Fragen, die genau einer Gruppe angehören.

### 5.7 Einordnung je Frage (TF2 neu, D39)

- **Grundlagen (G):** Die Lösung lässt sich aus der Frage selbst ableiten (Code, Daten, Fehlermeldung, gewünschtes Ergebnis oder allgemeines Programmierwissen).
- **Umgebung (U):** Die Lösung hängt an der Umgebung der fragenden Person: Betriebssystem, installierte Versionen, Konfiguration, Build, Container, Server, Netzwerk, Rechte, Cloud-Dienste, externe Dienste.
- **Sonstige (S):** keine konkrete Problemlösungsfrage (Meinung, Empfehlung, Konzept ohne Aufgabe, unverständlich). S ist **eng** definiert: Fragen zwischen G und U sind Grenzfälle, nicht S. Die Sprachmodelle ordnen ≈ 5 % als S ein.
- **Grenzfall:** Die drei Panel-Modelle sind nicht einstimmig (`2:1`); Label = Mehrheit. Ohne Mehrheit (`keine`) bleibt die Frage ohne Label und wird gezählt.
- **Abweichung:** anderes Label als die Panel-Mehrheit. „Fehler“ heißt es nur gegen menschliche Urteile (D39 Regel 11).
- Leitfaden `docs/kodierleitfaden_fragen.md` v0.3 (Variante Text + Tags), Prompt `config/prompts/fragen_tags.md` v1 (unverändert, Hash 2dfc55201c82). Ausführlich: `docs/methode_tf2.md`.

---

## 6 Arbeitspakete

Jedes AP hat: **Ziel · Eingaben · Ausgaben · Umsetzung · Akzeptanzkriterien**.

> **Umstellung vom 16.11.2026 (Absprache mit der Betreuerin):** Die im Exposé als menschliche Kodierung geplanten Schritte (Tags, Fragetexte, Themen benennen und prüfen) übernehmen **zwei lokale Sprachmodelle** als unabhängige Kodierinstanzen (AP16). Die Autor:innen prüfen nur noch Stichproben (seit 18.11.2026 auch das nicht mehr: Prüfung durch ein drittes Modell, D30). Aufbau und Kriterien des Exposés (Leitfaden, Kappa ≥ 0,61, Konsens, ≥ 8/10, Macro-F1 ≥ 0,70) bleiben. Dokumentation des KI-Einsatzes: `docs/ki_einsatz.md`; Modellwahl: `docs/modellwahl.md`. Die bereits erzeugten Handkodierbögen (`tags_kodierer_*`, `kalibrierung_*`, `kodierer_*`, `themen_benennen_probelauf.csv`) werden nicht mehr ausgefüllt.

### AP16 Kodierung durch lokale Sprachmodelle (neu)

- **Ziel:** Zwei lokale Sprachmodelle ordnen nach den Leitfäden ein: Tags (G/U/K), Fragetexte (G/U/S), Themennamen und Themenprüfung.
- **Modelle:** `qwen3.5:9b` (Kodierinstanz 1) und `phi4:14b` (Kodierinstanz 2, seit der Kalibrierung; vorher `olmo-3:7b-instruct`, D24) über Ollama; Begründung in `docs/modellwahl.md`.
- **Umsetzung:**
  - `src/sov/llm.py`: Aufruf der lokalen Ollama-API (`/api/chat`) mit JSON-Schema als Ausgabeformat, Temperatur 0, Seed `config.SEED`, Denkmodus aus; bei ungültiger Antwort bis zu 2 Wiederholungen; jede Rohantwort als JSONL in `results/llm/<aufgabe>_<modell>.jsonl` (mit Zeitstempel, Prompt-Hash); Modell-Digests und Ollama-Version in `results/llm_modelle.json`.
  - Anweisungen (Prompts) in `config/prompts/*.md`, erzeugt aus den Kodierleitfäden (Definitionen, Entscheidungsregeln, Ankerbeispiele). Die Prompts werden **nur an den 30 Kalibrierungsfragen bzw. 10 Übungstags** geschärft, nie an den 600 Fragen oder den 269 Tags.
  - Aufgaben: `tags` (269 × 2), `fragen` (630 × 2, Eingabe wie AP10 ohne Tags/Jahr/Score), `themen_namen` (Qwen), `themen_check` (beide, je 10 Titel × Thema).
  - Ausgaben im Format der bisherigen Bögen: `coding/tags/llm_tags_{qwen,phi}.csv`, `coding/questions/llm_fragen_{qwen,phi}.csv`, `coding/topics/llm_themen_*.csv`.
- **Prüfung des Konsenses (Validierung), seit 18.11.2026 durch eine dritte Modellfamilie (D29, D30; keine menschliche Prüfung, Absprache mit der Betreuerin):** Ministral 3 14B ordnet alle 269 Tags und 600 Fragen mit denselben Prompts ein (`scripts/16_llm_coding.py pruef-tags`, `pruef-fragen`); Kriterien aus D29 auf den Stichproben 40 Tags (alle 14 U + 26 zufällige G) und 100 Konsensfragen: `scripts/17_pruefung.py` → `results/pruefung.md`, danach AP07 erneut (Gegenprobe „pruef“). Ergebnisse gehen in `docs/ki_einsatz.md`. **Ergebnis 18.11.2026:** Tags κ = 0,85 (G 88 %, U 100 %), Fragen κ = 0,82 → beide Kriterien erfüllt; Gegenprobe „pruef“ Abstand 2024 +44,7.
- **Akzeptanz:** Digests und Einstellungen protokolliert; Wiederholung an 20 Einträgen ergibt identische Antworten; < 1 % ungültige Antworten nach Wiederholung; Laufzeit für 630 Fragen × 2 Modelle gemessen und dokumentiert.


### AP00 Einrichtung

- **Ziel:** lauffähige Umgebung.
- **Umsetzung:** `uv sync` (Basis), später `uv sync --group topics --group ml`. Git-Repository anlegen (`git init`), `data/`, `results/models/` und `.env` sind in `.gitignore`. Pfad zu den Rohdaten über `SOV_RAW_DIR` (Standard `../Datentest`).
- **Akzeptanz:** `uv run python -c "import sov.config as c; print(c.RAW_DIR.exists())"` gibt `True`; `uv run pytest` läuft.

### AP01 Datenbasis als Parquet

- **Ziel:** einmalige Umwandlung der Rohdaten in drei Tabellen mit allen abgeleiteten Feldern (Spalten siehe `docs/datenmodell.md`).
- **Eingaben:** `../Datentest/<Jahr>/{questions,answers}.jsonl.gz`, `_progress.json`.
- **Ausgaben:** `data/interim/questions.parquet`, `answers.parquet`, `texts.parquet`; `results/logs/build_dataset.md` (Datenprotokoll).
- **Umsetzung:**
  - `src/sov/io.py`: Rohdaten zeilenweise lesen (gzip, mehrere aneinandergehängte Blöcke beachten), je Jahr parallel (`concurrent.futures`, 8 Prozesse).
  - `src/sov/text.py`: `html_to_text(body, drop_code=True)`, Codeblöcke = `<pre>`; Code separat als Text; HTML-Entitäten auflösen; Leerraum zusammenfassen. Platzhalter `[CODE]` an Stelle entfernter Blöcke für die Klassifikation.
  - Abgeleitete Felder: `is_new_type`, `n_answers_7d`, `first_answer_hours`, `answered_7d`, `answered_24h`, `accepted_7d`, `body_len_nocode`, `has_code`, `code_chars`, `is_closed`, `closed_reason`, `n_ai_tags`.
  - Datenprotokoll: Fragen und Antworten je Jahr, Abgleich mit `_progress.json`, Antworten ohne zugehörige Frage, negative Antwortabstände, fehlende Felder.
- **Akzeptanz:**
  - Fragen je Jahr = `_progress.json` (z. B. 2022: 105.739, 2024: 23.161, 2026: 949); Summe 2.013.828, Antworten 3.025.782.
  - Median Textlänge weicht höchstens ±5 Zeichen vom Projektstand ab (2022: 426, 2024: 588, 2026: 719); falls nicht, Ursache im Protokoll erklären.
  - Tests in `tests/test_text.py` (Code-Entfernung, Entitäten) und `tests/test_window.py` (7-Tage-Grenzen, negative Abstände).
  - Laufzeit des gesamten Aufbaus unter 15 Minuten.

### AP02 Kennzahlen TF1 und TF3 neu berechnen

- **Ziel:** K1–K6, K8, K9 je Oktober, jeweils für „klassisch“ und „Score ≥ 1“.
- **Ausgaben:** `results/metrics_overview.md` (lesbare Übersicht), `data/processed/metrics_yearly.csv` (lang: `year, population, metric, value`; Anteile als 0–1), `changes.csv`, `closed_reasons.csv`, `data/processed/new_types.csv` (neue Fragetypen getrennt: Anzahl, Score, Antworten, akzeptiert, geschlossen), `data/processed/ai_tags_yearly.csv`, `data/processed/top_tags_yearly.csv` (Top 25).
- **Umsetzung:** `src/sov/metrics.py` mit einer Funktion je Kennzahl, Eingabe ist ein Polars-DataFrame. Veränderungen in Prozent und Cohens h in `data/processed/changes.csv`.
- **Akzeptanz:** Fragenzahlen identisch zum Projektstand; KI-Anteil 2022 ≈ 0,08 %, 2026 ≈ 1,7 % (Abweichung nur durch den Ausschluss neuer Typen erklärbar); Unit-Tests mit einer Mini-Tabelle von 6 Fragen, deren Kennzahlen von Hand ausgerechnet sind.

### AP03 Tag-Prüfung: Kandidaten, Synonyme, Brüche

- **Ziel:** Liste der Kandidaten-Tags (269 nach D15) plus Kontext für die blinde Einordnung, ohne Zahlen.
- **Ausgaben:** `data/processed/tags_candidates.csv` (Tag, Fragen 2022, intern), `data/processed/tag_wiki.csv` (Tag, Auszug aus dem Tag-Wiki), `data/processed/tag_synonyms.csv`, `results/logs/tag_audit.md`.
- **Umsetzung:**
  - Kandidaten aus `questions.parquet` (klassisch, 2022, ≥ 150).
  - Tag-Wiki-Auszüge und Synonyme über die Stack Exchange API: `/tags/{tags}/wikis` und `/tags/{tags}/synonyms`, bis zu 100 Tags je Anfrage, also wenige Anfragen. Dafür `../Datentest/scripts/se_api.py` wiederverwenden (Key bleibt in `../Datentest/.env`, wird nie ausgegeben).
  - Brüche finden: Tags, deren Anteil von einem Jahr aufs nächste auf < 10 % fällt oder auf 0 springt (Beispiel `selenium`), und Tags, die erst nach 2015 entstehen. Für jeden Fund im Protokoll eine Empfehlung (behalten, mit Nachfolger zusammenlegen, ausschließen). Die Entscheidung trifft das Team und trägt sie in `docs/entscheidungen.md` ein.
- **Akzeptanz:** genau 272 Kandidaten (oder Abweichung begründet); jeder Kandidat hat einen Wiki-Auszug oder den Vermerk „kein Wiki“.
- **Ergebnis (15.11.2026):** 272 Kandidaten, alle mit Wiki-Auszug; 28 API-Anfragen (die API erlaubt nur 20 Tags je Anfrage). Die 3 erkannten „Abbrüche“ sind Kandidaten, die heute Synonyme anderer Kandidaten sind. Bis 2022 tragen bis zu 1,7 % der Fragen eines Jahres ein altes Synonym, ab 2023 kaum noch → künstliche Sprünge am Schnitt. **D15 angenommen:** Synonyme werden vor jeder Tag-Auswertung zusammengeführt; danach 269 Kandidaten und keine Abbrüche mehr. 2 der 26 KI-Tags (`chatgpt`, `llm`) sind selbst Synonyme anderer KI-Tags der Liste, effektiv also 24; der KI-Anteil ändert sich dadurch nicht.

### AP04 Kodierbögen für die Tags

- **Ziel:** zwei getrennte, gleich aufgebaute Bögen, **ohne Fragezahlen, ohne Jahre, ohne Trends**.
- **Ausgaben:** `coding/tags/tags_kodierer_A.csv`, `coding/tags/tags_kodierer_B.csv`, Übungsbogen `coding/tags/uebung_10.csv` (10 Tags knapp unter der Schwelle, nicht in der Auswahl), Anleitung `coding/tags/LIESMICH.md`; CSV mit Semikolon für Excel/Numbers; Spalten `nr, tag, wiki_auszug, kategorie (G/U/K), unsicher (x), notiz`. Reihenfolge je Bogen zufällig (eigener Seed je Bogen), damit keine Reihenfolgeeffekte gleich wirken.
- **Umsetzung:** kleines Skript; Leitfaden `docs/kodierleitfaden_tags.md` finalisieren (Entwurf liegt bei).
- **Akzeptanz:** keine Spalte enthält Zahlen außer `nr`; beide Bögen enthalten dieselben 269 Tags.
- ~~**Mensch:** beide kodieren unabhängig.~~ **Seit 16.11.2026:** Die Einordnung übernehmen die beiden Modelle aus AP16 (`coding/tags/llm_tags_*.csv`); die Bögen dienen nur noch als Vorlage.

### AP05 Übereinstimmung Tags und Gruppen festlegen

- **Ziel:** Cohens Kappa zwischen den beiden Modellen (AP16), endgültige Gruppen (nur übereinstimmende Tags), Stichprobe von 40 Tags für die Prüfung durch das dritte Modell (D29, D30).
- **Ausgaben:** `results/agreement_tags.md` (Kappa gesamt, Übereinstimmung in Prozent, Kreuztabelle 3×3, Kappa je Kategorie gegen Rest), `data/processed/groups.json` (`{"G": [...], "U": [...]}`), Tabelle T4.
- **Umsetzung:** `src/sov/agreement.py` (`sklearn.metrics.cohen_kappa_score`, Bootstrap-Konfidenzintervall, 2.000 Wiederholungen).
- **Akzeptanz:** Kappa ≥ 0,61. Falls darunter: Leitfaden schärfen, zweite Runde nur für die strittigen Tags dokumentieren, Wert im Paper offenlegen (Exposé Abschnitt 6).

### AP06 Stichproben und Kodier-App für Fragen

- **Ziel:** 30 Kalibrierungsfragen, 600 Stichprobenfragen (50 je Jahr 2015–2026), davon 150 doppelt kodiert.
- **Ausgaben:**
  - `coding/questions/kalibrierung_30.csv` (aus 2015–2026, nicht in der Stichprobe)
  - `coding/questions/stichprobe_600.csv` (interne Liste mit Jahr, nur für die Auswertung)
  - `coding/questions/kodierer_A.csv`, `kodierer_B.csv` (A: alle 600; B: die 150 Doppelten; jeweils gemischte Reihenfolge)
  - `notebooks/kodier_app.py` (marimo)
- **Umsetzung:**
  - `src/sov/sampling.py`: geschichtete Zufallsstichprobe aus klassischen Fragen mit `config.SEED`. Die 150 Doppelten: geschichtet, etwa 12–13 je Jahr.
  - **Kodieransicht ohne Jahr, ohne Tags, ohne Score**, nur Titel und Text mit Codeblöcken (gekürzt auf 4.000 Zeichen). So sehen Menschen dasselbe wie das automatische Verfahren, und das Wissen um Jahr oder Tag beeinflusst die Einordnung nicht.
  - Kodier-App: zeigt eine Frage, Knöpfe G/U/S, Feld „unsicher“, speichert nach jedem Klick in die CSV des gewählten Kodierers, kann unterbrochen und fortgesetzt werden.
  - Aufteilung für AP10: Die 150 Doppelten sind die **Testmenge** (Konsenslabel nach Klärung), die übrigen 450 die Trainings- und Entwicklungsmenge. Die Testmenge wird in `coding/questions/split.csv` festgeschrieben.
- **Ergebnis (15.11.2026):** `coding/questions/` enthält `stichprobe_intern.csv` (Code → Frage, Jahr; nicht öffnen), `split.csv`, `ansicht.parquet` (0,4 MB, Titel + Original-HTML, ohne Jahr/Tags/Score – damit kann Gentian ohne Rohdaten kodieren), `kalibrierung_A/B.csv`, `kodierer_A.csv` (600), `kodierer_B.csv` (150), `LIESMICH.md`. Codes F001–F630 in Zufallsreihenfolge. Doppelte je Jahr 12 oder 13. App im Browser getestet (gegen eine Kopie der Bögen).
- **Akzeptanz:** Stichprobe reproduzierbar (zweimal erzeugen ergibt dieselben IDs); keine Überschneidung von Kalibrierung und Stichprobe; App läuft mit `uv run marimo run notebooks/kodier_app.py`.
- ~~**Mensch:** Kalibrierung, Kodierung, Konsens.~~ **Seit 16.11.2026:** Alle 630 Fragen ordnen beide Modelle ein (AP16). Die 30 Kalibrierungsfragen dienen zum Schärfen der Prompts. Die 100 Stichprobenfragen prüft seit D30 das dritte Modell (keine Kodier-App).

### AP07 Gruppenvergleich (TF2, Tags)

- **Ziel:** Index Grundlagen gegen Umgebung und seine Absicherung.
- **Ausgaben:** `data/processed/group_index.csv`, `permutation.csv` (+ `permutation_draws.parquet` für F10), `leave_one_out.csv`, `placebo.csv`, `tag_shift.csv`, `its_groups.csv` (Trendfortschreibung der Gruppenanteile, AP08 für TF2), Bericht `results/groups.md`.
- **Umsetzung** (`src/sov/groups.py`):
  1. Anteil und Index je Gruppe und Jahr (K7), auch für die Gegenproben „Score ≥ 1“ und „nur eine Gruppe“.
  2. **Permutationstest:** 10.000-mal zwei nicht überlappende Zufallsgruppen derselben Größe wie G und U aus denselben 269 Tags; Abstand der Indexwerte für 2023, 2024, 2025, 2026. Berichtet: Perzentil des beobachteten Abstands, p = (k + 1)/(N + 1), Median und 95-%-Quantil der Zufallsabstände. Vektorisiert über eine Matrix Tag × Jahr mit Fragezahlen, damit es in Sekunden läuft (Achtung: Fragen mit mehreren Tags einer Gruppe nur einmal zählen; dafür eine dünn besetzte Matrix Frage × Tag nutzen).
  3. **Weglassen einzelner Tags:** Abstand 2024 ohne jeweils einen Tag.
  4. **Placebo-Test:** gleiche Rechnung mit Basis 2019 = 100 und Vergleichsjahr 2021 (beide vor ChatGPT). Erwartung: kleiner Abstand.
  5. **Behaltensquote je Tag:** Anteil 2024 / Anteil 2022 und Vortrend Anteil 2022 / Anteil 2019, für alle 269 Tags mit Gruppe.
  6. **Gegenprobe Tag-Einordnung (D26):** Hauptauswertung mit den Gruppen der zweiten Runde (`data/processed/groups.json`: G 155, U 14). Schritte 1–4 zusätzlich mit den Gruppen der ersten Runde (`data/processed/groups_v1.json`: G 63, U 28) und mit dem Kern beider Runden (Tags, die in beiden Runden in derselben Gruppe sind: G 59, U 12). Berichtet wird, ob Richtung und Größenordnung des Abstands gleich bleiben (Tabelle im Anhang, ein Satz im Ergebnisteil).
- **Akzeptanz:** Mit den 20+20 Tags aus dem Projektstand reproduziert die Funktion die Werte 52,5 und 129,1 (Test); Permutation läuft < 1 Minute.

### AP08 Unterbrochene Zeitreihe (TF1, TF2)

- **Ziel:** Abweichung vom Trend für K1–K6, K8 und beide Gruppenanteile.
- **Ausgaben:** `data/processed/its_fit.csv` (je Kennzahl und Jahr: beobachtet, erwartet, Intervall, Abweichung), `data/processed/its_segmented.csv` (β2, β3 mit KI), Tabelle T3.
- **Umsetzung:** `src/sov/its.py` nach Abschnitt 5.5, `statsmodels.OLS` und `get_prediction().summary_frame(alpha=0.05)`.
- **Akzeptanz:** Unit-Test mit künstlicher Reihe (bekannter Sprung wird gefunden); für K1 2023 liegt der beobachtete Wert unter dem Vorhersageintervall (Plausibilitätsprüfung, keine Erwartung, die erzwungen wird).

### AP09 Doppelkodierung auswerten

- **Ziel:** Kappa zwischen den beiden Modellen über alle 600 Fragen; Konsens = gleiche Einordnung beider Modelle. Abweichende Fragen werden gezählt und nicht als Referenz genutzt.
- **Ausgaben:** `results/agreement_questions.md`, Tabelle T4 (zweite Zeile), `coding/questions/labels_600.csv` (nur Konsensfragen; Split wie bisher: Testmenge = die 150 markierten, Training = die übrigen 450), Prüfstichprobe: 100 Konsensfragen (D29/D30, `scripts/17_pruefung.py`).
- **Akzeptanz:** Kappa ≥ 0,61, sonst wie AP05.

### AP10 Automatische Einordnung von Fragetexten (TF2 ohne Tags)

- **Ziel:** Verfahren mit bestem Macro-F1 (≥ 0,70) wählen und auf 2.000 Fragen je Jahr anwenden.
- **Kandidaten** (alle **lokal**, alle auf denselben Eingaben: Titel + Text mit `[CODE]`-Platzhaltern bzw. gekürztem Code, ohne Tags, ohne Jahr):
  1. **Basislinie:** TF-IDF + logistische Regression (scikit-learn), trainiert auf den 450.
  2. **SetFit:** ein Sentence-Transformer (`config.SETFIT_BASE_MODEL`), mit den 450 Beispielen feinabgestimmt. Dafür ist SetFit gebaut: Klassifikation mit wenigen hundert Beispielen.
  3. **Zero-Shot-Modell ohne eigenes Training:** ein für Zero-Shot-Klassifikation trainiertes Modell (`config.ZERO_SHOT_MODEL`, Alternative `config.ZERO_SHOT_MODEL_ALT`). Jede Kategorie wird als Hypothesensatz aus dem Kodierleitfaden formuliert, z. B. „Die Lösung hängt von Betriebssystem, Versionen, Konfiguration oder Werkzeugen ab.“ Das Modell gibt an, welcher Satz am besten zum Fragetext passt. Das ist das „Sprachmodell ohne eigenes Training“ aus Exposé 5.2. Die Hypothesensätze werden **nur** mit den 450 entwickelt.
- **Regel gegen Überanpassung:** Die 150 Testfragen werden je Kandidat **genau einmal** am Ende ausgewertet. Vorher dient Kreuzvalidierung auf den 450 zur Auswahl von Einstellungen.
- **Rechenaufwand:** Basislinie in Sekunden, SetFit wenige Minuten, Zero-Shot auf ≈ 23.000 Fragen je nach Modellgröße 1–3 Stunden auf der Apple-GPU (`device="mps"`); kann über Nacht laufen. Vorher mit 200 Fragen die Laufzeit messen.
- **Ausgaben:** `results/classify/vergleich.csv` (Macro-F1, F1 je Klasse, Genauigkeit je Kandidat, mit Bootstrap-KI), Konfusionsmatrix des Gewinners, `data/processed/classified_sample.parquet` (question_id, year, label, Verfahren), `data/processed/text_group_shares.csv` (Anteil G/U/S je Jahr mit Wilson-Intervall), Modellkarte `results/classify/modell.md` (Modellname, Revision/Commit-Hash von Hugging Face, Paketversionen, Datum, Einstellungen, Hypothesensätze, Laufzeit).
- **Anwendung:** 2.000 zufällige klassische Fragen je Jahr 2015–2025, 2026 alle 949, ohne die 600 kodierten. Gegenprobe: Anteile mit der Konfusionsmatrix korrigieren (adjusted classify and count) und neben den Rohanteilen zeigen.
- **Modelle:** werden einmal von Hugging Face heruntergeladen und danach offline genutzt. Name und Revision stehen in `config.py`, damit der Lauf später exakt wiederholbar ist. Keine Cloud-API.
- **Stand 16.11.2026 (vorbereitet):** `scripts/10_classify.py` mit den Schritten `prepare` (erledigt: 630 kodierte + 22.829 Anwendungsfragen), `benchmark` (erledigt, `results/classify/laufzeit.md`), `select`, `test`, `apply`. Die Testmenge ist technisch gesperrt (`HoldoutLock`). Mit Platzhalter-Labels geprüft: Zufallsniveau ≈ 0,30, zweiter Testlauf wird abgelehnt. Laufzeit nach der Kodierung: etwa 40 min plus Anwendung (Zero-Shot groß ≈ 7 h).
- **Stand 18.11.2026 (fertig):** Referenz sind die 456 Konsensfragen aus AP09 (Training 335, Test 121 statt 150, weil nur Konsensfragen zählen). Auswahl per 5-facher Kreuzvalidierung (TF-IDF C = 0,5). Test je Kandidat einmal: SetFit 0,76, TF-IDF 0,58 (S nie vorhergesagt), Zero-Shot 0,51 (ordnet fast alles als U ein). Endmodell SetFit auf allen 456, angewendet auf 22.829 Fragen (Laufzeit ≈ 1 h). Nachbereitung `scripts/10b_classify_report.py`: Korrektur der Anteile über die Konfusionsmatrix (`data/processed/text_group_shares_adjusted.csv`), Modellkarte, Bericht. Einschränkungen: nur 3 S-Testfragen, daher breites Intervall und unsichere S-Korrektur; die Konfusionsmatrix stammt vom Testmodell (335 Fragen), nicht vom Endmodell (456).
- **Akzeptanz:** Gewinner hat Macro-F1 ≥ 0,70 auf den 150. Falls kein Kandidat das erreicht: Ergebnis trotzdem berichten, Textanalyse nur als Hinweis deuten, im Paper offenlegen.

### AP11 Themenanalyse (TF3)

- **Ziel:** Themen der Fragetitel je Jahr 2015–2026.
- **Eingabe:** je Oktober 2015–2026 gleich viele Titel, so viele wie 2026 klassische Fragen hat (≈ 880–949), zufällig mit Seed. Zusammen etwa 11.000 Titel.
- **Probelauf (1.000 Titel, gleich verteilt über die Jahre):**
  - **A: BERTopic** mit lokalem Embedding-Modell (`config.EMBEDDING_MODEL`, Alternative `config.EMBEDDING_MODEL_ALT`), UMAP mit festem `random_state`, HDBSCAN, c-TF-IDF mit KeyBERTInspired-Darstellung, Reduktion auf 20–40 Themen. BERTopic ist für kurze Texte wie Titel geeignet, weil es mit Satz-Embeddings statt Wortzählungen arbeitet.
  - **B: NMF** (Non-negative Matrix Factorization) auf TF-IDF der Titel (scikit-learn), gleiche Themenzahl. Das ist ein etabliertes klassisches Verfahren als Vergleich und kommt mit kurzen Texten besser zurecht als LDA.
  - **Themennamen** vergibt Qwen3.5-9B aus den Schlüsselwörtern und 5 typischen Titeln je Thema (AP16; vorher: die Autor:innen). Geprüft wird danach mit **anderen**, zufällig gezogenen Titeln, von beiden Modellen unabhängig (keine Durchsicht durch die Autor:innen, D30).
  - Beide Verfahren werden mit der Themenprüfung aus Abschnitt 9 bewertet (10 zufällige Titel je Thema, beide unabhängig). Gewählt wird das Verfahren mit dem höheren Anteil bestandener Themen (≥ 8/10 passend).
- **Stand Probelauf (16.11.2026):** 1.008 Titel (84 je Oktober). BERTopic: 21 Themen, 48 % Ausreißer vor der Zuordnung; NMF mit 21 Themen. Beide in `coding/topics/themen_benennen_probelauf.csv` gemischt (T01–T42), Ablauf in `coding/topics/LIESMICH.md`. Ein zweiter Lauf ergibt identische Themen. Schritte `pilot-checks` und `pilot-eval` sind mit Testdaten geprüft.
- **Hauptlauf** mit dem gewählten Verfahren auf allen ~10.600 Titeln (882 je Oktober); danach Themenprüfung erneut.
- **Stand 18.11.2026 (Probelauf geprüft):** Qwen benannte die 42 Themen (`coding/topics/llm_themen_namen_probelauf.csv`, 6 × „unclear“), Qwen und Phi-4 prüften je 10 Titel (κ = 0,69 [0,60; 0,77], 89 %). Bestanden: BERTopic 1/21, NMF 1/21 (mittlere Passung 26 % gegen 17 %) – unentschieden (`results/topics/probelauf_bewertung.md`). Regeln D27 und D28 vor dem jeweiligen Lauf festgelegt: beide Verfahren im Hauptlauf (10.584 Titel, je 30 Themen, zweiter Lauf identisch), Gewinner nach Anteil bestandener Themen, bei Gleichstand nach mittlerer Passung.
- **Stand 18.11.2026 (Hauptlauf fertig):** Qwen benannte je 30 Themen (BERTopic 0, NMF 9 × „unclear“); Prüfung κ = 0,60 (BERTopic) bzw. 0,50 (NMF). Bestanden: BERTopic 1/30 (Ruby on Rails), NMF 0/30, mittlere Passung je 22 %. **Gewinner BERTopic** (D28), Kriterium ≥ 80 % verfehlt → Themenanalyse nur als Hinweis; inhaltlich gedeutet wird nur das bestandene Thema, die übrigen erscheinen als „nicht bestätigt“. Ursache (Prüftitel angesehen): Die fünf typischen Titel je Thema sind einheitlich, zufällige Titel desselben Themas aber breit gemischt (z. B. „Pandas“ mit Google Sheets, SQL und R); 42 % der Titel waren vor der Zuordnung Ausreißer. Ausgaben: `data/processed/topics.parquet`, `topic_shares.csv`, `results/topics/themen.md`, `themen_{bertopic,nmf}.csv`, `modell_{bertopic,nmf}.json`.
- **Ausgaben:** `data/processed/topics.parquet` (question_id, year, topic_id), `data/processed/topic_shares.csv`, `results/topics/themen.md` (Name, Beschreibung, 5 Beispieltitel mit Link, Anteil vor/nach), Prüfbögen `coding/topics/themen_check_{A,B}.csv`.
- **Akzeptanz:** ≥ 80 % der Themen bestehen die Prüfung; Ergebnisse mit festem Seed und fester Modellrevision reproduzierbar (zweiter Lauf ergibt dieselben Themen); Modellkarte `results/topics/modell.md`.

### AP12 Datenprüfung und Literaturabgleich

- **Ziel:** Richtigkeit der Daten und Einordnung.
- **Umsetzung:**
  - 20 zufällige Fragen (Seed) mit Link, Erstellzeit, Tags, Zahl der Antworten im Fenster, Zeit bis zur ersten Antwort, akzeptiert ja/nein in `coding/checks/datenpruefung_20.csv`. **Automatisch (seit 16.11.2026):** Das Skript fragt die 20 Fragen erneut über die API ab und vergleicht Antwortzahl, Zeitpunkte und akzeptierte Antwort; Abweichungen werden erklärt (z. B. seitdem gelöschte Antworten). Die Autor:innen sehen das Ergebnis durch.
  - Literaturabgleich: Rückgang der Fragen 2022 → 2023 (bisher −50,5 %) neben Burtch et al. (2024) und del Rio-Chanona et al. (2024) stellen. Beachten: andere Zeiträume und Vergleichsdesigns, deshalb nur Richtung und Größenordnung vergleichen.
  - Neue Fragetypen: aus den Daten belegt (2025 kaum Votes, keine Akzeptanz; 2026 mit Votes und Akzeptanz, AP02/T9). Optional: 5 + 5 Fragen auf der Website ansehen (5 Minuten).
- **Ausgaben:** `results/checks.md`, `coding/checks/datenpruefung_20.csv`, `coding/checks/antworten_10.csv` (`scripts/12_checks.py`, D31).

### AP13 Abbildungen, Tabellen, Kennzahlen fürs Paper

- **Ziel:** alle Abbildungen aus Abschnitt 7 und Tabellen aus Abschnitt 8 mit einem Befehl.
- **Umsetzung:** `src/sov/figures/<id>.py` mit je einer Funktion `make()`; `scripts/13_figures.py` ruft alle auf. Tabellen als CSV, Markdown und LaTeX. `results/kennzahlen.json` sammelt alle im Text genannten Zahlen (z. B. `tf2.abstand_2024`), damit im Paper keine Zahl von Hand abgeschrieben werden muss.
- **Stand 15.11.2026:** F01–F06, F17 (erstes Feld) und F18 fertig und angesehen (`scripts/13_figures.py`, Bausteine in `src/sov/figures/common.py`). F21 erst nach der Tag-Kodierung (Blindheit). Gruppenabbildungen (F08–F16, F23) und das zweite Feld von F17 folgen nach AP05/AP07. **Stand 18.11.2026:** F08–F13 und F23 fertig und angesehen (`src/sov/figures/gruppen.py`); F14 und F15 fertig und angesehen (`src/sov/figures/klassifikation.py`); offen F16, F17 (zweites Feld), F21. **Stand 19.11.2026:** alle Abbildungen F01–F21 und F23 fertig und angesehen (neu: F16, F17 zweites Feld, F19, F20, F21; F22 gehört zu AP15); Tabellen T1–T10 (dazu T4a/T4b Kreuztabellen) als CSV/Markdown/LaTeX in `tables/` (`scripts/13_tables.py`, Sammeldatei `tables/tabellen.md`, LaTeX mit booktabs/adjustbox geprüft); `results/kennzahlen.json` und `results/ergebnisse.md` (`scripts/13_report.py`), D32.
- **Akzeptanz:** `make figures tables` läuft ohne Fehler; jede Abbildung einmal angesehen (Beschriftungen überlappen nicht, Farben nach Abschnitt 3.3); `results/ergebnisse.md` fasst die Kernaussagen je Teilfrage mit Verweis auf Abbildung und Tabelle zusammen.

### AP14 Sichtbare Antwortende: Wer zeigt, dass er sich auskennt? (fest eingeplant)

> **Seit 29.11.2026 (D34):** Der Leonardi-Teil der Forschungsfrage ist gestrichen. Im Paper bleiben nur A1 (Antwortende je Oktober), Antwortende je 100 Fragen und A2 (Antwortende je Gruppe, absolut) als Teil des Antwortverhaltens. A3 (Expert:innen), A4 (Konzentration), A5 (Kontinuität über Jahre) und die Begründung unten (Metawissen) gelten nicht mehr; sie bleiben nur als Rechnung in `results/answerers_*.md` dokumentiert. F23 entfällt.

- **Ziel:** messen, wessen Wissen auf Stack Overflow sichtbar bleibt, getrennt nach Grundlagen und Umgebung.
- **Begründung (für Kapitel 2a und 3c des Papers):**
  1. **Metawissen ist Wissen über Personen.** Leonardi (2014) beschreibt Metawissen als Wissen darüber, *wer was weiß* und *wer wen kennt*. Es entsteht, weil Dritte fremde Kommunikation mitlesen und vom Inhalt einer Nachricht auf das Wissen der Absendenden schließen (*message transparency*). Auf Stack Overflow ist jede Antwort ein solches Signal: Sie verbindet einen Namen öffentlich mit einem Problem und seiner Lösung.
  2. **Fragen zeigen, *was* besprochen wird, Antwortende zeigen, *wessen* Wissen sichtbar wird.** Ohne die Antwortenden spräche die Arbeit über Leonardi, würde aber nur Themen zählen. Mit ihnen wird der Kernbegriff (wer weiß was) direkt gemessen.
  3. **Das Exposé behauptet es bereits.** Abschnitt 7 endet mit „Sichtbar bliebe dann vor allem, wer sich mit bestimmten Umgebungen auskennt.“ Das ist eine Aussage über Personen. AP14 prüft sie, statt sie nur aus Fragezahlen abzuleiten.
  4. **Es fällt unter die Forschungsfrage.** Diese nennt ausdrücklich „Antwortverhalten“ und „die Sichtbarkeit von Wissen im Sinne von Leonardi“. Neue Daten sind nicht nötig, die Antwortenden stehen schon in den Rohdaten.
  5. **Es schließt eine Lücke aus Exposé Abschnitt 3.** Kim et al. (2026) untersuchen Antwortende nach Rolle, aber für alle Themen zusammen und nur bis 2023. AP14 trennt nach Grundlagen und Umgebung und reicht bis 2026.
  6. **Wiederholung macht Kompetenz erkennbar.** Eine einzelne Antwort ist ein schwaches Signal. Wer im selben Monat mehrfach im selben Bereich antwortet, wird für Mitlesende als Ansprechperson erkennbar. Deshalb gibt es neben der Zahl der Antwortenden auch „erkennbare Expert:innen“.
- **Kennzahlen** (nur Antworten im 7-Tage-Fenster, nur klassische Fragen, je Oktober):

  | ID | Kennzahl | Definition |
  |---|---|---|
  | A1 | Sichtbare Antwortende | verschiedene Nutzerkonten mit ≥ 1 Antwort |
  | A2 | Antwortende je Gruppe | verschiedene Konten mit ≥ 1 Antwort auf eine Frage der Gruppe G bzw. U; als Index (2022 = 100) und je 100 Fragen der Gruppe |
  | A3 | Erkennbare Expert:innen je Gruppe | Konten mit ≥ `config.EXPERT_MIN_ANSWERS` (= 3) Antworten auf Fragen derselben Gruppe im selben Oktober; Index 2022 = 100 |
  | A4 | Konzentration | Anteil der Antworten von den aktivsten 10 % der Antwortenden |
  | A5 | Kontinuität | Anteil der Antwortenden eines Oktobers, die schon im Oktober des Vorjahres geantwortet haben |

- **Deutung:** Die Zahl der Antwortenden muss sinken, wenn es weniger Fragen gibt. Aussagekräftig ist deshalb der **Vergleich der Gruppen** (Index G gegen U, wie in AP07) und die Abweichung vom Trend (AP08), nicht die absolute Zahl. Die Erwartung aus dem Exposé lautet: Erkennbare Expert:innen für Umgebung bleiben anteilig eher erhalten als die für Grundlagen.
- **Grenzen:** Ein Nutzerkonto ist nicht immer eine Person. Antworten gelöschter Konten fehlen (vorab geprüft: 1,6 % der Fenster-Antworten 2015, 1,1 % 2022, 0,6 % 2024, im Protokoll berichten). Reputation wird nicht verwendet, weil sie ein heutiger Wert ist.
- **Datenschutz:** Nutzer-IDs werden nur gezählt, nie in Tabellen, Abbildungen oder Berichten ausgegeben. Es gibt nur Aggregate je Jahr und Gruppe.
- **Vorab geprüfte Größenordnung:** 2022 gab es 30.538 Antwortende (6.695 mit ≥ 3 Antworten), 2024 8.623 (1.434), 2026 489 (78). Je Gruppe reicht das bis 2024 gut, 2025/2026 nur als Bestätigung.
- **Ausgaben:** `data/processed/answerers_yearly.csv`, `answerers_groups.csv`, Abbildungen F07 und F23, Tabelle T10.
- **Abhängigkeit:** A1, A4 und A5 laufen nach AP01; A2 und A3 brauchen die Gruppen aus AP05.
- **Stand 15.11.2026:** A1, A3 (gesamt), A4, A5 mit Trendabweichung fertig (`scripts/14_answerers.py`, `results/answerers_overview.md`, F07). 2024 gegenüber Trend: Antwortende −69 %, Expert:innen (≥ 3) −75 %, Anteil der aktivsten 10 % 49 % statt 58 %, schon im Vorjahr aktiv 23 % statt 16 %. Achtung: Diese Verläufe hängen mechanisch an der Fragenzahl; belastbar ist erst der Gruppenvergleich.
- **Stand 18.11.2026:** A2/A3 je Gruppe für Runde 2 (Hauptauswertung), Runde 1 und Kern (D26) fertig (`group_answerer_metrics`, `data/processed/answerers_groups.csv`, `its_answerers_groups.csv`, F23). Beide Gruppen verlieren 2024 rund 70–80 % ihrer Antwortenden; bei Umgebung bleiben anteilig etwas mehr sichtbar (Index 2024: Antwortende G 24 / U 30, Expert:innen G 19 / U 30). Der Abstand ist viel kleiner als bei den Fragen (AP07), weil die Antwortenden je Frage bei Grundlagen stärker steigen; 2025/2026 kein Abstand mehr (kleine Fallzahlen).
- **Akzeptanz:** Unit-Test mit Mini-Daten (bekannte Zahl Antwortender, Expert:innen, Konzentration); A1 für 2022 = 30.538 (Vorabprüfung); keine Nutzer-ID in irgendeiner Ausgabedatei (Test durchsucht `data/processed/` und `results/`).

### AP15 KI-Erwähnungen im Fragetext (optional)

- Anteil Fragen, die ChatGPT, Copilot, Claude, Gemini, „AI generated“ o. Ä. im Text erwähnen (Wortliste mit Wortgrenzen in `config/ai_mentions.txt`, 50 Treffer von Hand prüfen). Zeigt, ob Fragende auf Stack Overflow kommen, nachdem eine KI nicht geholfen hat. Ergänzt K9 (KI-Tags). Abbildung F22.

### TF2 neu: AP17–AP24 (D39)

> **Stand 03.12.2026:** Die Prüfung vom 02.12.2026 (`docs/plan_tf2.md`) zeigte, dass die bisherigen Wege für TF2 nicht ausreichen: D35 scheiterte an 3 Sonstige-Testfragen, Grenzfälle wurden nie geprüft, der Tag-Weg erfasst nur einen kleinen Teil der Umgebungsfragen. AP17–AP24 bauen die Einordnung je Frage aus Text + Tags neu auf. **Alle Regeln stehen vorab in D39.** Befunde, Begründungen und Zeitplan: `docs/plan_tf2.md`; Methodenblatt: `docs/methode_tf2.md`. AP07, AP10 und D35 bleiben unverändert und werden Gegenproben.

### AP17 Rechenumgebung und Wiedergabe

- **Ziel:** Die drei Panel-Modelle laufen auf dem PC wie auf dem Mac; Training ist wiederholbar.
- **Umsetzung:** `scripts/ollama_projekt.ps1` startet einen zweiten Ollama-Server mit Standardeinstellungen auf Port 11435 (auf dem PC stürzt Phi-4 sonst wegen `OLLAMA_FLASH_ATTENTION`/`OLLAMA_KV_CACHE_TYPE` ab); `sov.device.make_deterministic`; `scripts/21_tf2_umgebung.py` mit den Schritten `inventar`, `wiedergabe`, `determinismus`, `bericht` (`make tf2-umgebung`).
- **Ausgaben:** `results/tf2_mixed/umgebung.md` (dazu `umgebung.json`, `wiedergabe_*.jsonl`); Abschnitt „pc“ in `results/llm_modelle.json`.
- **Akzeptanz:** 0 ungültige Antworten; Phi-4 und Ministral ≥ 29/30 gleiche Labels wie auf dem Mac (Qwen nur berichtet, solange sein Digest abweicht); zweimaliges Training eines kleinen Modells ergibt identische Vorhersagen.
- **Ergebnis 03.12.2026:** Phi-4 30/30, Ministral 30/30, Qwen 26/30 (anderer Digest, nur berichtet), 0 ungültig; SetFit zweimal in getrennten Prozessen trainiert: 450/450 gleiche Labels, Wahrscheinlichkeiten bitgleich. Hochgerechnete Laufzeit AP19 ≈ 2,6 h. Offen für AP20: Die festgelegte Revision von `all-mpnet-base-v2` liegt auf dem PC nicht vor und muss einmal geladen werden.

### AP18 Präregistrierung und Methodenblatt TF2

- **Ziel:** Alle Regeln stehen fest, bevor ein neues Label entsteht; jeder kann nachlesen, wie TF2 gemessen wird.
- **Ausgaben:** D39 in `docs/entscheidungen.md`; AP17–AP24 und Definition 5.7 in diesem Plan; `docs/methode_tf2.md`; F28 (Ablaufdiagramm); Klarstellungen in `UEBERBLICK.md` und `results/ergebnisse.md` (F25 zeigt eine Gegenprobe; „88 %“ gilt nur für eindeutige Fragen; Sonstige erklärt; „gestützt“ statt „bestätigt“); Eintrag in `docs/ki_einsatz.md`; Aufgaben in `AUFGABEN_TEAM.md`.
- **Akzeptanz:** D39 datiert vor dem ersten Lauf von AP19; `methode_tf2.md` beantwortet: Wie wurden die Tags festgelegt? Wie viele Fragen sind G, U, S? Was ist ein Grenzfall?

### AP19 Neue Stichprobe und Einordnung durch das Modell-Panel

- **Ziel:** Genug eingeordnete Fragen für Training und eine echte Prüfmenge, auch für Sonstige und für die Jahre nach 2022.
- **Eingaben:** `questions.parquet`, `texts.parquet`; Prompt `fragen_tags` v1 unverändert; Projekt-Server (AP17).
- **Umsetzung:** Stichprobe nach D39 Regel 4 (Trainingspool 200 je Jahr + 450 alte Trainingsfragen; gesperrte Prüfmenge 100 je Jahr, 2022 und 2024 je 200; Seed `SEED + 200 + Jahr`; ohne die 630 bisher kodierten). Qwen, Phi-4 und Ministral ordnen alle ein; Referenz = Mehrheit mit Spalte `sicherheit`. Gültigkeit der Referenz nach Variante B (D40): ein viertes Modell eines weiteren Entwicklers ordnet alle 1.400 Prüffragen ein; es wird vor dem Lauf nach K1–K7 ausgewählt und an den 30 Kalibrierungsfragen auf Lauffähigkeit geprüft (Prompt unverändert). Laufzeit ≈ 2,6 h plus ≈ 25 min für das vierte Modell, im Hintergrund (vorher ankündigen).
- **Ausgaben:** `coding/questions/tf2/llm_*.csv`, `coding/questions/tf2/panel.csv`; `results/tf2_mixed/panel.md` (Verteilung je Modell und Jahr, Fleiss-κ, Krippendorffs α, Gwets AC1, Anteil Grenzfälle je Jahr, PC/Mac auf den 450 alten Fragen); T11.
- **Akzeptanz:** < 1 % ungültige Antworten; Kriterium (a) aus D39 berechnet und berichtet.
- **Ergebnis 03.12.2026:** Lauf 08:08–10:49 (2,7 h). Ungültig 1 von 12.750 Antworten (Ministral), viertes Modell 0 von 1.400. Panel einstimmig 3.122, Grenzfall 1.103, ohne Mehrheit 25 (18 im Pool, 7 in der Prüfmenge; fehlen in Training und Bewertung). Fleiss-κ 0,64 (2015–2022 0,64; 2023–2024 0,62; 2025–2026 0,61), AC1 0,76. Mehrheit im Pool G 1.791, U 921, S 120; Prüfmenge G 888, U 461, S 44. **Kriterium (a): κ(Gemma 4 12B, Panel-Mehrheit) = 0,69 [0,65; 0,72], n = 1.393 → erfüllt**; einstimmig 0,82, Grenzfälle 0,34. PC/Mac auf den 450 alten Fragen: Phi-4 98 %, Ministral 96 %, Qwen 82 % (anderer Digest). `results/tf2_mixed/panel.md`.

### AP20 Klassifikator trainieren, auswählen, einmal prüfen

- **Ziel:** Ein Klassifikator, der Titel, Text, Code **und Tags** liest und Wahrscheinlichkeiten liefert, die stimmen.
- **Umsetzung:** Kandidaten, Auswahl nur per 5-facher Kreuzvalidierung, Kalibrierung, Schwelle „unsicher“, ein Endmodell auf dem ganzen Pool, jeder Kandidat genau einmal auf der Prüfmenge – alles nach D39 Regel 6; neue Sperrdatei `results/tf2_mixed/testlaeufe.json`. Vorher die Revisionen von `all-mpnet-base-v2` (festgelegt) und `microsoft/deberta-v3-base` in `config.MODEL_REVISIONS`. Laufzeit ≈ 2 h im Hintergrund.
- **Ausgaben:** `results/tf2_mixed/vergleich.csv`, `konfusion.json`, `fehler.md` (Abweichung je Zeitraum, je Sicherheit, je Längen-Fünftel, sicher/unsicher, Kalibrierung), Modellkarte; F29, T12.
- **Akzeptanz:** Kriterium (b) aus D39 berechnet; Rolle der Messung nach D39 Regel 8 eingetragen.
- **Ergebnis 03.12.2026:** Kreuzvalidierung auf 2.832 Pool-Fragen mit Mehrheit: TF-IDF (C = 0,5) Macro-F1 0,66 [0,62; 0,69], **SetFit 0,74 [0,71; 0,77]**, DeBERTa 0,74 [0,71; 0,76] → SetFit gewählt (Eintrag „auswahl“ in der Sperrdatei um 14:06, vor dem Öffnen der Prüfmenge). Kalibrierung SetFit: Temperatur 2,36, ECE 0,154 → 0,015; Schwelle „unsicher“ 0,80. Prüfmenge (1.393 Fragen mit Mehrheit, je Kandidat einmal): **SetFit Macro-F1 0,77 [0,72; 0,81] → Kriterium (b) erfüllt**; Genauigkeit 85,1 %; F1 G/U/S 0,89/0,79/0,63; nur berichtet: TF-IDF 0,73, DeBERTa 0,75. **Rolle: Hauptmessung für TF2 (Kriterien (a) und (b) erfüllt).** Abweichung von der Panel-Mehrheit 14,9 %; 2015–2022 12,4 %, 2023–2024 19,8 %, 2025–2026 19,1 % (deshalb Korrektur je Zeitraum, AP22); einstimmig 7,3 %, Grenzfälle 36,9 %; unsicher 42,0 % gegen sicher 12,6 % (Gegenprobe „unsicher weglassen“ gültig). Technik (D42): Erster Lauf brach durch einen Treiberfehler der Grafikkarte ab (TF-IDF und SetFit übernommen); DeBERTa mit Gradient Checkpointing (gleiche Einstellungen). Endmodelle vor dem Prüflauf an 8 Pool-Fragen probeweise geladen. `results/tf2_mixed/fehler.md`, `vergleich.csv`, `modell.json`.

### AP21 Alle Fragen einordnen

- **Ziel:** Label und Wahrscheinlichkeiten für alle 1.291.695 klassischen Fragen 2015–2026.
- **Umsetzung:** wie `scripts/19_text_all.py` (jahresweise, fortsetzbar) mit dem gespeicherten Endmodell aus AP20, nie mit einem auf der Prüfmenge trainierten Modell; `data/interim/tf2_mixed/<jahr>.parquet` mit `label, p_G, p_U, p_S, unsicher`. Laufzeit vorher an 2.000 Fragen messen.
- **Akzeptanz:** zweite Vorhersage mit dem gespeicherten Modell auf 10.000 Fragen identisch; Summe je Jahr = Fragen je Jahr.
- **Ergebnis 03.12.2026:** SetFit-Endmodell aus AP20 ordnete alle 1.291.695 klassischen Fragen 2015–2026 in 63 Minuten ein (`data/interim/tf2_mixed/alle/<jahr>.parquet`). Laufzeit vorab gemessen an den 882 klassischen Fragen 2026 (das Jahr hat weniger als 2.000; Schätzung 65 Minuten). Wiedergabe: 10.000 von 10.000 Labels und Unsicher-Markierungen gleich, größte Abweichung einer Wahrscheinlichkeit 6·10⁻⁶; Summe je Jahr = Fragen je Jahr. `results/tf2_mixed/anwendung.json` → Akzeptanz erfüllt.

### AP22 Zählen und korrigieren

- **Ziel:** Anzahl und Anteil G/U/S je Jahr, gezählt und korrigiert, mit 95-%-Intervall.
- **Umsetzung:** Prediction-Powered Inference je Zeitraum (D39 Regel 9) in `src/sov/quantify.py` als reine Funktionen mit Tests an Hand-Beispielen; Forman (2008) je Zeitraum als Gegenprobe. Kennzahlen wie D34: Fragen je Kategorie absolut, Anteil an allen Fragen, Veränderung 2022 → 2024 in %, Differenz U − G in Pp. mit Intervall, Placebo 2019 → 2021, Fortschreibung des U-Anteils 2015–2022.
- **Ausgaben:** `data/processed/tf2_counts.csv` (lange Form), `results/tf2_mixed/bericht.md`, `tf2.haupt.*` in `results/kennzahlen.json`.
- **Ergebnis 03.12.2026:** Oktober 2022 → 2024, korrigiert je Zeitraum: Grundlagenfragen −82,5 % [−84,1; −80,8], Umgebungsfragen −67,8 % [−72,1; −63,5], **Differenz U − G +14,7 Pp. [+8,9; +20,4]** (gezählt +15,7, Forman +15,3). Anteil Umgebung an G + U 30,0 % → 44,1 % [39,3; 48,9]; 2015–2022 zwischen 29,6 und 30,5 %. Placebo 2019 → 2021 −0,7 Pp. [−0,8; −0,7]. Der U-Anteil 2024 liegt 47 % über der Fortschreibung 2015–2022 (oberhalb des Prognoseintervalls). Ausgaben vorhanden → Akzeptanz erfüllt.

### AP23 Zerlegung und Gegenproben

- **Umsetzung:** Veränderung des U-Anteils 2022 → 2024 (und Placebo 2019 → 2021) zerlegt in „zwischen den Tags“ und „innerhalb der Tags“ (Kitagawa 1955; jede Frage zu gleichen Teilen auf ihre Kandidaten-Tags, Fragen ohne Kandidaten-Tag als eigene Gruppe) in `src/sov/decompose.py`, Test: beide Teile ergeben exakt die Gesamtänderung; dieselbe Rechnung nach Längen-Fünfteln; Weglassen der unsicheren 10 % mit Grenzen; Score ≥ 1; ohne KI-Fragen (D37-Wortliste, KI-Tags); Tag-Weg, Text-Weg und D35 unverändert daneben.
- **Ausgaben:** `data/processed/tf2_zerlegung.csv`, F30, T13, Abschnitt „Gegenproben“ in `results/tf2_mixed/bericht.md`.
- **Ergebnis 03.12.2026:** Zerlegung nach Tags: 14,14 Pp. = 3,91 zwischen + 10,23 innerhalb der Tags (rund 72 % innerhalb); nach Längen-Fünfteln 3,27 + 10,87; Placebo 0,01 Pp. Beide Teile ergeben die Gesamtänderung (Test `tests/test_decompose.py`, nachgerechnet an `tf2_zerlegung.csv`). Gegenproben (gezählt): ohne die unsicheren 10 % +16,7 Pp. (gültig), nur Score ≥ 1 +9,9 Pp., ohne KI-Fragen +15,1 Pp.; Tag-Weg +9,7, Text-Weg AP10 +16,0, D35 +15,2. F30 und T13 vorhanden → Akzeptanz erfüllt.

### AP24 Abbildungen, Tabellen, Texte

- **Umsetzung:** F25 neu (Hauptmessung: gezählt, korrigiert mit Intervall; 2025/2026 heller), F26/F27 mit der Hauptmessung zuerst, F28 mit den Zahlen aus AP19–AP22, F29, F30; T6 und T7c aktualisieren, T11–T13 neu; Texte in `results/ergebnisse.md`, `UEBERBLICK.md`, `docs/ki_einsatz.md`, `AUFGABEN_TEAM.md`.
- **Akzeptanz:** jede Abbildung angesehen (keine Überlappungen); jede Zahl im Text aus `kennzahlen.json`; nur eine Messung heißt „Hauptmessung“ (oder keine, D39 Regel 8); keine Ursachenbehauptungen.
- **Ergebnis 03.12.2026:** F25–F30 neu erzeugt und jede angesehen; Überlappungen in F25, F27 und F29 behoben. T6, T7c und T11–T13 aktualisiert (alle 19 Tabellen neu erzeugt). Texte in `results/ergebnisse.md` (aus `kennzahlen.json` erzeugt), `UEBERBLICK.md`, `docs/methode_tf2.md` (Abschnitt 5.1, Textbaustein 4b), `docs/ki_einsatz.md` und `AUFGABEN_TEAM.md`. Als „Hauptmessung“ gilt nur Text + Tags (D39); die Suche nach Ursachenwörtern ergab keinen Treffer. Die Zahlen in `UEBERBLICK.md` und `docs/methode_tf2.md` wurden von Hand übertragen und stichprobenweise mit `kennzahlen.json` verglichen. Nicht geprüft: Durchsicht durch das Team (offen in `AUFGABEN_TEAM.md`).

### TF3 neu: AP25–AP27 (D43)

> **Stand 04.12.2026:** D37 (BERTopic mit Qwen3-Embedding, nur Titel, alle Fragen, Mac) bestand die Prüfung nicht: 75 von 431 Themen, 44 % der Prüftitel passen. Eine Durchsicht von 40 abgelehnten Prüftiteln zeigt: Meist ist der **Name zu eng** (richtige Technik, anderes Teilproblem), seltener ist das **Thema gemischt**. AP25–AP27 gehen beides an und prüfen vorher auf einer Stichprobe, was hilft, damit kein zweiter langer Lauf mit unbrauchbarem Ergebnis entsteht. D37 bleibt berichtet. Regeln vorab in D43.

### AP25 Modellvergleich auf einer Stichprobe (D43 Teil A)

- **Ziel:** Vor dem Hauptlauf an denselben Fragen messen, welche Eingabe (Titel / Titel + Text), welches Vektormodell (Qwen3-Embedding-0.6B, gte-modernbert-base, MiniLM), welches Verfahren (BERTopic, FASTopic, BERTopic mit zugeordneten Ausreißern) und welche Benennung (Prompt v1 / v2) die meisten Fragen richtig einordnet.
- **Eingaben:** 100.000 zufällige klassische Fragen 2015–2026, davon 400 Prüffragen (für alle Kandidaten gleich); `texts.parquet` (Fließtext ohne Code, 500 Zeichen).
- **Umsetzung:** `scripts/26_tf3_vergleich.py` (Schritte stichprobe, embed, fit, sheets, namen, check, wahl, eval); Kennzahlen in `src/sov/topics/evaluate.py`, Eingabe in `src/sov/topics/text_input.py`; Prompts `themen_namen_v2`, `themen_check_v2`, `themen_wahl` (neu, vor dem Lauf festgelegt).
- **Ausgaben:** `results/tf3_vergleich/bericht.md`, `vergleich.csv`, `auswahl.json`, Modellkarten `modell_*.json`; Modellantworten `results/llm/tf3v-*`.
- **Akzeptanz:** Sieger nach der Regel aus D43 (7) bestimmt, ohne nachträgliche Änderung; Laufzeiten gemessen; Zeitschätzung für AP26 liegt vor, bevor AP26 startet.
- **Ergebnis (04.12.2026):** Sieger **K8** (75,3 % richtig eingeordnet, Trennschärfe 74,5 %); Details in D43 Teil B und `results/tf3_vergleich/bericht.md`.

### AP26 Hauptlauf auf allen Fragen (D43 Teil B)

- **Ziel:** Themen aller 1.291.695 klassischen Fragen 2015–2026 mit dem Sieger aus AP25; dazu das Modell nur 2023–2026 (wie D37) und KI als Thema.
- **Vorgehen:** Einstellungen des Siegers K8 (Qwen3-Embedding-0.6B auf Titel + Text, BERTopic wie D37, Namen v2, Ausreißer dem ähnlichsten Thema zugeordnet) und die Prüfung (1.000 neue Prüffragen, je 500 aus 2015–2022 und 2023–2026, ohne die 100.000 aus AP25) sind in D43 Teil B festgelegt. `scripts/27_tf3_haupt.py` in drei Stufen: **Block A** = Stufe 1 (Vektoren, Themenmodelle haupt/post/seed2, Zuordnung, Ziehungen, ≈ 2 h 50 min) + Stufe 2 (Namen, Prüffragen, Wahltest, **Zwischenhalt**, ≈ 40 min); **Block B** = Stufe 3 (Prüfung je Thema für Zuordnung, haupt und post, KI-Themen, KI-Treffer, Auswertung, ≈ 5 h). Jeder Block unter 10 Stunden, auf der Grafikkarte (Vektoren) bzw. über den Ollama-Projektserver.
- **Akzeptanz (D43 Teil B):** Hauptmessung, wenn in beiden Zeiträumen ≥ 70 % der Prüffragen richtig eingeordnet sind (beide Modelle „passt“, mit Wilson-Intervall); am Zwischenhalt geprüft, Block B nur bei erfülltem Kriterium. Das frühere Kriterium (≥ 80 % der Themen bestehen ≥ 8/10, D27/D37) wird weiter berichtet, je Thema mit „bestanden ja/nein“.

### AP27 Auswertung TF3, Abbildungen, Texte

- **Ziel:** TF3 beantworten: welche Themen, wie häufig, Veränderung vor/nach ChatGPT, wie oft und seit wann KI das Thema ist.
- **Ausgaben:** F19, F20, F22, Erweiterung F18; T8 und KI-Tabelle; `kennzahlen.json`, `ergebnisse.md`, `UEBERBLICK.md`, `docs/ki_einsatz.md`.

---

## 7 Diagrammkatalog

„Pflicht“ = gehört ins Paper. „Anhang“ = Anhang oder Gegenprobe. „Optional“ = nur bei Zeit.

### TF1 Umfang und Antwortverhalten

| ID | Inhalt | Form | Daten | Status |
|---|---|---|---|---|
| F01 | Fragen je Oktober 2008–2026, neue Fragetypen als eigener Teil | Linie (lineare Achse) mit kleinem zweiten Feld in Log-Skala | metrics_yearly | Pflicht |
| F02 | Fragen 2015–2026 gegen Fortschreibung des Trends 2015–2022 | Punkte + Trendlinie gestrichelt + Vorhersageband, **lineare Achse** (D34) | its_fit | Pflicht |
| F03 | Antwortverhalten: K2, K3, K4, K5, K6 mit Fortschreibung | 5 kleine Felder (Small Multiples), gemeinsame x-Achse | metrics_yearly, its_fit | Pflicht |
| F04 | Abweichung vom Trend 2023–2026 je Kennzahl in % | Punktdiagramm (Kennzahlen als Zeilen, Jahre als Punkte), 0-Linie | its_fit | Pflicht |
| F05 | Gegenprobe Score ≥ 1 für K2–K6 | wie F03, zwei Linien (alle / Score ≥ 1) | metrics_yearly | Anhang |
| F06 | Verteilung der Zeit bis zur ersten Antwort 2019, 2022, 2023, 2024, 2025 | empirische Verteilungsfunktion, Log-x | questions | Pflicht |
| F07 | Antwortende (A1) und Antwortende je 100 Fragen 2008–2026 (seit D34 ohne A4/A5) | 2 Felder, linear | answerers_yearly | Pflicht |

### TF2 Grundlagen und Umgebung

| ID | Inhalt | Form | Daten | Status |
|---|---|---|---|---|
| F08 | Fragen je Gruppe 2008–2026: Anzahl (links, mit Veränderung 2022 → 2024 in %) und Anteil an allen Fragen (rechts); seit D34 statt Index | 2 Felder, je 2 Linien, linear | group_index | Pflicht (Hauptabbildung) |
| F09 | Anteile in % (nicht indexiert) für G, U und keine Gruppe | Linien | group_index | Anhang |
| F10 | Permutationstest: Differenz der Veränderung U − G in Prozentpunkten, 10.000 Zufallsgruppen und beobachteter Wert | Histogramm + senkrechte Linie; Felder für 2023–2026 | permutation | Pflicht |
| F11 | Veränderung der Fragen je Tag 2022 → 2024 in %, alle Tags beider Gruppen (seit D34 statt Behaltensquote) | sortiertes Punktdiagramm, Farbe = Gruppe, Linie = alle Fragen | tag_shift | Pflicht |
| F12 | Vortrend (Veränderung 2019 → 2022) gegen Veränderung 2022 → 2024 je Tag, in % | Streudiagramm, Farbe = Gruppe, lineare Achsen | tag_shift | Anhang |
| F13 | Weglassen einzelner Tags, Gegenproben und Placebo-Test (Differenz in Pp.) | Spanne als Punkt mit Balken | leave_one_out, placebo | Anhang |
| F14 | Textbasierte Anteile G/U/S je Jahr 2015–2026, seit D36 aus allen Fragen gezählt (roh und korrigiert), daneben Anteile aus Tags und Texten (seit D34 statt Index) | 2 Felder: Linien | text_counts_all, group_index | Pflicht |
| F15 | Güte der Verfahren: Macro-F1 je Kandidat mit KI; Konfusionsmatrix des Gewinners | 2 Felder: Punkte mit Balken; Heatmap | classify | Anhang |
| F16 | Gruppenindex nach Schließung: Anteil geschlossener Fragen je Gruppe | Linien | questions | Optional |
| F24 | Drei Messwege (D35): Anteil Umgebung aus Tag-Gruppen, Text (AP10) und Text mit Referenz aus Text + Tags (D35), beide Text-Messungen roh, weil die Korrektur für D35 nicht bestimmt ist; seit D36 aus allen Fragen gezählt; rechts Fragen je Kategorie aus D35 gezählt | 2 Felder, Linien, linear | text_counts_all, group_index | Anhang (Gegenprobe) |
| F25 | Zusammensetzung aller Fragen 2015–2026 nach Fragetext (AP10, alle Fragen gezählt, D36): oben Anzahl je Kategorie (Balkenhöhe = alle klassischen Fragen), unten Anteil in %, Strich = Grenze G/U nach Korrektur (Forman 2008); 2025/2026 heller (Bestätigung) | 2 Felder, gestapelte Balken, linear | text_counts_all | Pflicht (Hauptabbildung TF2, seit 01.12.2026). **Zeigt bis AP24 den Text-Weg AP10, also eine Gegenprobe (D39)**; in AP24 durch die neue Hauptmessung ersetzt (erledigt 03.12.2026) |
| F26 | Vorher/nachher: Veränderung der Fragen je Gruppe in %, 2019 → 2021 (Placebo) gegen 2022 → 2024, je Messweg (Tags, AP10, D35); Differenz U − G in Pp.; Linie = alle Fragen | 2 Felder, horizontale Balken | group_index, text_counts_all | Pflicht |
| F27 | Anteil Umgebung an Grundlagen + Umgebung je Messweg 2015–2026, Band = Spannweite 2015–2022 (ersetzt die Niveau-Vermischung in F24 links) | 3 kleine Felder, gleiche Achse | group_index, text_counts_all | Anhang (Gegenprobe) |
| F28 | Ablaufdiagramm TF2: drei Messwege von allen klassischen Fragen bis zur Zählung, mit Fallzahlen an jedem Schritt; neue Messung (D39) bis AP19–AP22 mit den geplanten Mengen | Kästen und Pfeile | groups.json, tags_candidates.csv, labels_600*.csv, kennzahlen.json, config | Pflicht (Methode) |
| F29 | Abweichung des Klassifikators von der Panel-Mehrheit auf der Prüfmenge: je Zeitraum, eindeutig/Grenzfall, sicher/unsicher (D39) | Punkte mit Intervall | tf2_mixed | Pflicht |
| F30 | Zerlegung der Veränderung des U-Anteils 2022 → 2024 (und 2019 → 2021) in „zwischen den Tags“ und „innerhalb der Tags“; U-Anteil 2022 und 2024 für die 20 häufigsten Tags | Balken; Punktdiagramm | tf2_zerlegung | Pflicht |

### TF3 Inhalte

| ID | Inhalt | Form | Daten | Status |
|---|---|---|---|---|
| F17 | Textlänge (Median, Interquartilsband) 2008–2026, dazu je Gruppe G/U | Linie mit Band; 2 Felder | metrics_yearly | Pflicht |
| F18 | KI-Bezug: Anteil mit KI-Tag 2015–2026; daneben die häufigsten KI-Tags 2023–2026 | Linie; horizontale Balken | ai_tags_yearly | Pflicht |
| F19 | Themenanteile je Jahr (Themen × Jahre) | Heatmap, eine Farbe hell → dunkel, Themen nach Veränderung sortiert | topic_shares | Pflicht |
| F20 | Gewinner und Verlierer: Veränderung der Themenanteile (Mittel 2015–2022 gegen Mittel 2023–2026) | divergierende Balken (Blau/Rot) | topic_shares | Pflicht |
| F21 | Rangverlauf der Top-10-Tags 2015–2026 | Rangdiagramm (Bump Chart) | top_tags_yearly | Optional |
| F22 | KI-Erwähnungen im Fragetext (AP15) | Linie | questions/texts | Optional |

### Sichtbare Antwortende (AP14, gehört zu TF1 und TF2)

| ID | Inhalt | Form | Daten | Status |
|---|---|---|---|---|
| ~~F23~~ | ~~Antwortende (A2) und erkennbare Expert:innen (A3) je Gruppe, Index 2022 = 100~~ – **entfällt (D34)** | – | – | – |

---

## 8 Tabellenkatalog

| ID | Inhalt | Kapitel |
|---|---|---|
| T0 | Datengrundlage je Oktober: Fragen, neue Typen, Score ≥ 1, Antworten, im Fenster, Fragen je Gruppe absolut, Stichprobengrößen (neu, D34) | 3a |
| T1 | Kennzahlen K1–K9 je Oktober 2008–2026 (Basis für alle Linien) | Anhang |
| T2 | Veränderung 2022 → 2024/2025/2026 in %, Cohens h | 4a |
| T3 | Unterbrochene Zeitreihe: Abweichung vom Trend 2023/2024, β2, β3 | 4a |
| T4 | Übereinstimmung: Kappa Tags, Kappa Fragen, Kreuztabellen | 3e |
| T5 | Gruppen: Tags in G und U (vollständige Liste) | Anhang |
| T6 | Gruppenvergleich: Fragen je Gruppe 2022/2024, Veränderung in %, Differenz in Pp. mit p, Anteil U, Spanne beim Weglassen, Placebo (seit D34 ohne Index) | 4b |
| T7 | Vergleich der Klassifikationsverfahren | 3d / Anhang |
| T7b | Einordnung je Frage aus Text + Tags (D35): Kandidaten auf eigener gesperrter Testmenge, Referenz-κ, Prüfmodell | 3d / Anhang |
| T7c | Alle klassischen Fragen 2015–2026 je Kategorie aus dem Fragetext, beide Text-Klassifikatoren, gezählt (D36), mit Wiedergabe-Prüfung | 3d / Anhang |
| T8 | Themen: Name, Beschreibung, Beispiel mit Link, Anteil vorher/nachher, Prüfergebnis | 4c |
| T9 | Neue Fragetypen 2025/2026: Anzahl, Antworten, akzeptiert, geschlossen | 4a |
| T10 | Antwortende (A1), je 100 Fragen und je Gruppe (A2) für 2015, 2022, 2024, 2026, Veränderung in % (seit D34 ohne A3–A5) | 4a/4b |
| T11 | Panel (D39): Verteilung G/U/S je Modell und Mehrheit, Anteil Grenzfälle je Zeitraum, Fleiss-κ, Krippendorffs α, Gwets AC1, Prüfung der Referenz durch das vierte Modell (D40) | 3b/3e |
| T12 | Klassifikator (D39): Kandidaten mit Macro-F1 aus der Kreuzvalidierung und auf der Prüfmenge, Abweichung je Zeitraum, eindeutig/Grenzfall, sicher/unsicher | 3d/3e |
| T13 | Zerlegung zwischen/innerhalb der Tags und nach Länge; Gegenproben der Hauptmessung | 4b |

---

## 9 Evaluation (Abgleich mit Exposé Abschnitt 6)

| Prüfung | AP | Wer | Umfang | Kriterium | Werkzeug |
|---|---|---|---|---|---|
| Einordnung der Tags | AP16/05 | zwei Modelle unabhängig | 269 Tags | Kappa ≥ 0,61 | `llm.py` + `agreement.py` |
| Prüfung Tags (D29, D30) | AP05 | drittes Modell (Ministral 3 14B) | 14 U + 26 zufällige G-Tags | κ ≥ 0,61 und je Gruppe ≥ 80 % | `scripts/17_pruefung.py` |
| Kalibrierung | AP16 | Claude Code | 30 Fragen außerhalb | Prompt geschärft | `config/prompts/` |
| Doppelkodierung | AP16/09 | zwei Modelle unabhängig | 600 Fragen | Kappa ≥ 0,61 | `llm.py` + `agreement.py` |
| Prüfung Fragen (D29, D30) | AP09 | drittes Modell (Ministral 3 14B) | 100 zufällige Konsensfragen | κ ≥ 0,61 | `scripts/17_pruefung.py` |
| Klassifikation | AP10 | Skript | 150 Konsensfragen | Macro-F1 ≥ 0,70 | `classify/` |
| Themen | AP11/16 | zwei Modelle unabhängig | 10 Titel je Thema | ≥ 8/10 passen | `llm.py` |
| Datenabfrage | AP12 | Skript (API) | 20 Fragen | stimmt mit Website | `scripts/12_checks.py` |
| Literatur | AP12 | Claude Code (Originalartikel gelesen); Autor:innen prüfen die Zitate | Rückgang 2022 → 2023 | Richtung und Größenordnung | `checks.md` |
| Antwortende | AP14 | Skript (API, D31) | 10 zufällige Antworten | Antwort und Konto stimmen mit Website; Anteil ohne Konto berichtet | `checks.md` |
| Wiedergabe PC/Mac (D39) | AP17 | Skript | je Modell 30 Fragen außerhalb der Testmenge; kleines Modell zweimal trainiert | ≥ 29/30 gleich (Phi-4, Ministral); bitgleich | `scripts/21_tf2_umgebung.py` |
| Panel TF2 (D39) | AP19 | drei Modelle unabhängig | 2.850 Trainingsfragen + 1.400 Prüffragen | nur berichtet (Fleiss-κ, α, AC1) | `llm.py` + `agreement.py` |
| Gültigkeit der Referenz (D39, D40) | AP19 | viertes Modell eines weiteren Entwicklers (Variante B; keine menschliche Prüfung) | alle 1.400 Prüffragen | κ ≥ 0,61 gegen die Panel-Mehrheit | `llm.py` + `agreement.py` |
| Klassifikator TF2 (D39) | AP20 | Skript | 1.400 Prüffragen, je Kandidat einmal | Macro-F1 ≥ 0,70 (G/U/S) | `classify/` |

---

## 10 Zeitplan

Die menschlichen Aufgaben stehen gesammelt und abhakbar in [AUFGABEN_TEAM.md](AUFGABEN_TEAM.md).

| Zeitraum | Arbeitspakete | Menschliche Arbeit | Meilenstein (Exposé) |
|---|---|---|---|
| 16.11.–22.11. | AP00, AP01, AP02, AP03, AP04; Leitfäden finalisieren | Leitfäden lesen und anpassen; Entscheidungen zu Tag-Brüchen | Leitfäden stehen |
| 16.11.–29.11. | AP16 (Modelle, Prompts, Läufe), AP05, AP09, AP07, AP11 | keine Einordnung durch die Autor:innen (D30); Ergebnisse durchsehen | Gruppen festgelegt, Kodierung abgeschlossen |
| 30.11.–06.12. | AP10, AP12, AP14 (Gruppen), AP13 | Durchsicht der Ergebnisse | Datenerhebung abgeschlossen |
| 03.12.–14.12. | AP17–AP24 (TF2 neu, D39; Zeitplan in `docs/plan_tf2.md` Abschnitt 8) | keine Einordnung durch die Autor:innen (D40); Ergebnisse durchsehen | Hauptmessung TF2 steht |
| 07.12.–14.12. | Puffer, Gegenproben | erste Deutung | – |
| 15.12.–21.12. | AP13, Gegenproben, ggf. AP15 | Abbildungen ansehen, erste Deutung | Erste Ergebnisse stehen |
| 22.12.–06.01. | Puffer | | |
| ab Januar 2027 | Paper; Zahlen nur aus `results/kennzahlen.json` | | laut Kursplan |

Tipp zur Verteilung: Während die Menschen kodieren, kann Claude Code an den Paketen arbeiten, die keine Kodierung brauchen (AP02, AP03, AP08, AP14 A1/A4/A5, Basislinie in AP10, Probelauf in AP11).

---

## 11 Präzisierungen und Abweichungen gegenüber dem Exposé

Diese Punkte sind beim Planen aufgefallen. Sie sollten im Methodenteil stehen und in `docs/entscheidungen.md` übernommen werden.

1. **Neue Fragetypen sind 2026 nicht mehr ohne Votes.** Das Exposé schreibt, sie hätten „keine Votes und keine akzeptierte Antwort“. In den Daten stimmt das für Oktober 2025 (Fragen mit `advice`: 0 % akzeptiert, 74 % mit Score 0). Im Oktober 2026 haben sie aber Scores und akzeptierte Antworten (`best-practices`: 43 % akzeptiert, `advice`: 19 %). AP12 prüft das auf der Website; der Satz im Exposé muss für das Paper angepasst werden. Die getrennte Auswertung bleibt trotzdem sinnvoll, weil es eine andere Art von Frage ist.
2. **Kodierende sehen weder Jahr noch Tags** der 600 Fragen (AP06). Das ist strenger als im Exposé und verhindert, dass das Wissen um den Zeitpunkt die Einordnung beeinflusst.
3. **Testmenge gesperrt:** Die 150 Doppelten werden nur einmal am Ende zur Auswahl des Verfahrens genutzt (AP10).
4. **Placebo-Test 2019 → 2021** ergänzt den Permutationstest (AP07).
5. **Antwortverhalten ohne neue Fragetypen:** Das Exposé nennt den Ausschluss nur für akzeptierte Antworten. Der Plan schließt sie bei allen Antwortkennzahlen aus, weil sie anders funktionieren.
6. **Nur lokale Modelle.** Exposé 5.2 und 5.3 lassen das Verfahren offen und nennen „ein Sprachmodell ohne eigenes Training“ bzw. „Verfahren, bei denen ein Sprachmodell Themen vorschlägt“. Umgesetzt wird das mit lokalen Modellen: ein Zero-Shot-Klassifikationsmodell (AP10) und BERTopic mit lokalem Embedding-Modell gegen NMF (AP11). Themennamen vergeben die Autor:innen. Im Paper so beschreiben; Modellnamen und Revisionen kommen in den Anhang.
7. **Antwortende (AP14)** gehören zu „Antwortverhalten“ (TF1). Seit 29.11.2026 (D34) ist der Leonardi-Teil der Forschungsfrage gestrichen; im Paper nur A1, Antwortende je 100 Fragen und A2 je Gruppe (Abschnitt 3c, Ergebnisse 4a/4b).
8. **269 statt 272 Tags (D15, angenommen am 15.11.2026):** 3 der 272 Tags sind heute Synonyme anderer Kandidaten. Alte Fragen tragen bis 2022 oft noch das Synonym, neue werden automatisch abgebildet; ohne Zusammenführen entstünden künstliche Sprünge am Schnitt. Nach dem Zusammenführen bleiben 269 Tags. Im Paper die Zahl anpassen und den Grund nennen. Außerdem: 2 der 26 KI-Tags sind Synonyme anderer KI-Tags der Liste (effektiv 24).
9. **Kodierung durch zwei lokale Sprachmodelle statt durch die Autor:innen (16.11.2026, Absprache mit der Betreuerin):** Kappa zwischen den Modellen statt zwischen Personen; seit D30 prüft ein drittes Modell statt der Autor:innen (40 Tags, 100 Fragen). Offenlegen im Methodenteil; Textbausteine in `docs/ki_einsatz.md`, Begründung in `docs/modellwahl.md`.
10. ~~**Vorwissen bei der Tag-Einordnung**~~ entfällt, weil die Modelle die Tags einordnen (die Rückgänge aus der Voruntersuchung kennen sie nicht aus unseren Daten).

---

## 12 Risiken und Gegenmaßnahmen

| Risiko | Wirkung | Gegenmaßnahme |
|---|---|---|
| Kappa < 0,61 | Gruppen angreifbar | Kalibrierung, Leitfaden schärfen, zweite Runde; offenlegen |
| Gruppen werden sehr klein (viele „K“) | Index schwankt stark | Größe der Gruppen berichten; Permutation mit gleicher Größe macht es vergleichbar |
| Kein Verfahren erreicht Macro-F1 0,70 | Textanalyse schwach | als Hinweis deuten; Tag-Analyse bleibt Hauptbefund |
| 2025/2026 sehr klein (5.262 / 949) | große Schwankungen | Intervalle zeigen, als Bestätigung markieren |
| Tag-Brüche (Umbenennung) | falsche Rückgänge | AP03 vor jeder Tag-Zeitreihe |
| Zero-Shot-Modell zu schwach für die feine Unterscheidung G/U | Kandidat 3 fällt aus | SetFit ist meist stärker; Gewinner wird nach Macro-F1 gewählt, Ergebnis aller Kandidaten berichten |
| Lokale Modelle zu langsam | Zeitplan | Laufzeit an 200 Fragen messen, Apple-GPU nutzen, kleineres Modell (Alternative in `config.py`), über Nacht laufen lassen |
| Modellversionen ändern sich auf Hugging Face | Wiederholbarkeit | Revision (Commit-Hash) festschreiben, Modellkarte je Lauf |
| Antwortende sinken mit der Fragezahl (AP14) | Scheinbefund | nur Gruppenvergleich und Trendabweichung deuten, zusätzlich je 100 Fragen |
| Gelöschte Fragen fehlen, ältere Jahre bereinigter | Verzerrung | Gegenprobe Score ≥ 1; in den Grenzen nennen |
| Kriterium der neuen TF2-Runde verfehlt (D39) | keine Hauptmessung | Regel D39 (8): alle drei Wege nebeneinander, offen benannt; keine weitere Runde |
| Abweichung des Klassifikators nach 2022 höher als davor | Trend teilweise Messartefakt | Prüfmenge je Zeitraum und Korrektur je Zeitraum (AP20, AP22) |

---

## 13 Offene Entscheidungen fürs Team

1. ~~Sprachmodell für AP10/AP11~~ **entschieden (15.11.2026): nur lokale Modelle** (D10).
2. **Format des Papers** (Word, LaTeX, Typst). Die Abbildungen gehen in jedem Fall (PDF/PNG), Tabellen werden in allen drei Formaten erzeugt.
3. ~~Umgang mit Tag-Brüchen~~ **entschieden (15.11.2026): Synonyme zusammenführen** (D15). Danach gibt es keine Brüche mehr.
4. ~~Sichtbare Antwortende~~ **entschieden (15.11.2026): fest eingeplant als AP14** (D11). Offen bleibt nur AP15 (KI-Erwähnungen, optional).
5. **Schwelle für „erkennbare Expert:innen“** (Voreinstellung ≥ 3 Antworten je Gruppe und Monat). Gegenprobe mit ≥ 2 und ≥ 5 einplanen.
6. ~~E1: Dürfen die Autor:innen 200 Prüffragen blind einordnen?~~ **entschieden (03.12.2026, D40): Variante B.** Die Betreuerin stellte es frei; das Team verzichtet wegen des Aufwands (5 ECTS). Ein viertes Modell prüft die Referenz; D30 bleibt. Folge: Eine Fehlerquote gegen Menschen gibt es nicht, nur die Abweichung vom Modellpanel.
7. ~~E2–E5~~ **entschieden (02.12.2026, D39):** neue, letzte TF2-Runde ja (E2); „unsicher“ nur im Anhang (E3); eigener Ollama-Projekt-Server (E4); DeBERTa-v3-base als dritter Kandidat (E5).

---

## 14 Zuordnung zur Gliederung des Papers

| Kapitel (Exposé 9) | Inhalte aus diesem Plan |
|---|---|
| 2a ~~Leonardi (2014)~~ → Stack Overflow als öffentlicher Wissensaustausch (D34) | Forschungsstand Exposé 3; Literaturabgleich `results/checks.md`; Klassifikationsliteratur `docs/feedback_abgleich.md` Abschnitt 4 |
| 3a Daten und Zeitraum | Abschnitt 5.1–5.2, Datenprotokoll AP01, **T0**, T9 |
| 3b Grundlagen- und Umgebungsfragen | Leitfäden, AP04–AP06, T4, T5 |
| 3c Kennzahlen | Abschnitt 5.3–5.5, A1/A2 aus AP14 |
| 3d Gruppenvergleich und Themenanalyse | AP07, AP10, AP11, T7; TF2 neu: AP19–AP22, `docs/methode_tf2.md`, F28, T11, T12 |
| 3e Evaluation | Abschnitt 9, T4 |
| 4a Umfang und Antwortverhalten | F01–F07, T2, T3, T10 |
| 4b Grundlagen und Umgebung | F08, F10, F11, F14, T6; nach AP24: F25 (neu), F26, F29, F30, T13 |
| 4c Inhalte | F17–F20, T8 |
| 5 Diskussion und Grenzen | Abschnitt 11–12, Gegenproben F05, F09, F12, F13 |
| Anhang | T1, T5, F05, F09, F13, F15, Leitfäden, Abfragen |

---

## 15 Statusübersicht

Claude Code setzt nach jedem abgeschlossenen AP den Haken und trägt das Datum ein.

| AP | Inhalt | Status | Datum |
|---|---|---|---|
| AP00 | Einrichtung | ☑ | 15.11.2026 |
| AP01 | Datenbasis Parquet | ☑ | 15.11.2026 |
| AP02 | Kennzahlen TF1/TF3 | ☑ | 15.11.2026 |
| AP03 | Tag-Prüfung (D15 angenommen) | ☑ | 15.11.2026 |
| AP04 | Kodierbögen Tags (Leitfaden finalisieren: Team) | ☑ | 15.11.2026 |
| AP05 | Kappa Tags, Gruppen (Runde 1 κ 0,37; Runde 2 endgültig κ 0,22; G 155, U 14 aus Konsens, D25; Prüfung 40 Tags durch drittes Modell bestanden, κ 0,85, D30) | ☑ | 18.11.2026 |
| AP06 | Stichproben, Kodier-App | ☑ | 15.11.2026 |
| AP07 | Gruppenvergleich (`scripts/07_groups.py`, `results/groups.md`; Abstand 2024: Runde 2 +44,4, Runde 1 +59,5, Kern +55,1; Permutation p < 0,01 für 2023/2024 in allen Varianten; Placebo ≈ 0; Abbildungen F08–F13 fertig) | ☑ | 18.11.2026 |
| AP08 | Unterbrochene Zeitreihe (TF1; Gruppen folgen in AP07) | ☑ | 15.11.2026 |
| AP09 | Doppelkodierung (κ 0,55 < 0,61; Konsens 456 Fragen; Prüfung 100 Fragen durch drittes Modell bestanden, κ 0,82, D30) | ☑ | 18.11.2026 |
| AP10 | Klassifikation (Gewinner SetFit, Macro-F1 0,76 [0,56; 0,94] auf 121 Testfragen, nur G/U 0,89; 22.829 Fragen eingeordnet; U-Anteil 2021 29 % → 2024 49 %, korrigiert 23 % → 49 %; `results/classify/bericht.md`) | ☑ | 18.11.2026 |
| AP11 | Themenanalyse (Probelauf unentschieden 1:1; Hauptlauf nach D28: BERTopic 1/30 bestanden, NMF 0/30 → Kriterium 80 % verfehlt, nur als Hinweis; `results/topics/themen.md`; offen: F19/F20; keine Durchsicht durch die Autor:innen, D30) | ☑ | 18.11.2026 |
| AP12 | Datenprüfung, Literatur (20 Fragen: 2 mit Abweichungen, alle erklärt – 1 Frage gelöscht, 1 neue Frage mit gelöschten Antworten; 10/10 Antworten gleich; Literatur: Richtung gleich, Rückgang hier größer als die Schätzungen mit Vergleichsplattform; `results/checks.md`, D31) | ☑ | 18.11.2026 |
| AP13 | Abbildungen, Tabellen, Kennzahlen (21 Abbildungen F01–F21 und F24 (D35); Tabellen T0–T10, T7b und T7c (D36); `results/kennzahlen.json`, `results/ergebnisse.md`; seit D34 ohne Index und Log-Skalen in den Hauptabbildungen; offen nur F22 aus AP15, optional) | ☑ | 29.11.2026 |
| AP14 | Antwortende (seit D34 im Paper nur A1, je 100 Fragen und A2 je Gruppe; A3–A5 nur dokumentiert; F23 entfällt; 2022 → 2024: Antwortende −71,8 %, auf Grundlagenfragen −75,8 %, auf Umgebungsfragen −69,8 %) | ☑ | 29.11.2026 |
| AP15 | KI-Erwähnungen (optional) | ☐ | |
| AP16 | Kodierung durch lokale Sprachmodelle (Tags, Fragen, Themen benennen und prüfen abgeschlossen; Prüfung des Konsenses durch die dritte Modellfamilie bestanden: Tags κ = 0,85, Fragen κ = 0,82, D30; keine menschliche Prüfung) | ☑ | 18.11.2026 |
| D35 | Zweite Messung je Frage aus Text + Tags (Feedback): Referenz κ 0,59, Prüfmodell κ 0,90 (bestätigt); Gewinner SetFit ohne Tags Macro-F1 0,60 < 0,70 (keine der 3 S-Testfragen erkannt, nur G/U 0,91) → nach Regel nur Gegenprobe; Forman-Korrektur nicht bestimmt → rohe Anteile; U roh 28 % → 43 % (2022 → 2024); `results/classify_tags/bericht.md`, F24, T7b; alter Weg unverändert | ☑ | 30.11.2026 |
| D36 | Vollerhebung statt Stichprobe für beide Text-Klassifikatoren: alle 1.291.695 klassischen Fragen 2015–2026 eingeordnet (`scripts/19_text_all.py`, ≈ 20 h); Wiedergabe 98,2 % / 98,9 %; gezählt 2022 → 2024 AP10 G −83 %, U −67 %, D35 G −82 %, U −67 % (Differenz +15,2 Pp.); Rollen unverändert; `results/classify_all/bericht.md`, T7c, F14/F24 gezählt | ☑ | 01.12.2026 |
| AP17 | Rechenumgebung und Wiedergabe TF2 (Projekt-Server Port 11435; Phi-4 30/30, Ministral 30/30 wie auf dem Mac, Qwen 26/30 bei anderem Digest; Training bitgleich wiederholbar; `results/tf2_mixed/umgebung.md`) | ☑ | 03.12.2026 |
| AP18 | Präregistrierung D39, Methodenblatt `docs/methode_tf2.md`, F28, Klarstellungen in `UEBERBLICK.md` und `results/ergebnisse.md` | ☑ | 03.12.2026 |
| AP19 | Neue Stichprobe und Einordnung durch das Modell-Panel; Prüfung der Referenz durch ein viertes Modell (D40) (4.250 Fragen, 1 ungültige Antwort; Fleiss-κ 0,64; Kriterium (a) κ = 0,69 [0,65; 0,72] erfüllt; `results/tf2_mixed/panel.md`) | ☑ | 03.12.2026 |
| AP20 | Klassifikator trainieren, auswählen, einmal prüfen (SetFit; Prüfmenge Macro-F1 0,77 [0,72; 0,81], Kriterium (b) erfüllt → Hauptmessung; `results/tf2_mixed/fehler.md`) | ☑ | 03.12.2026 |
| AP21 | Alle Fragen einordnen (1.291.695 Fragen, Wiedergabe 10.000/10.000; `results/tf2_mixed/anwendung.json`) | ☑ | 03.12.2026 |
| AP22 | Zählen und korrigieren (PPI je Zeitraum; Differenz U − G +14,7 Pp. [+8,9; +20,4]; `results/tf2_mixed/bericht.md`) | ☑ | 03.12.2026 |
| AP23 | Zerlegung und Gegenproben (rund 72 % innerhalb der Tags; Gegenproben +9,9 bis +16,7 Pp.) | ☑ | 03.12.2026 |
| AP24 | Abbildungen, Tabellen, Texte TF2 (F25–F30, T11–T13; Durchsicht durch das Team offen) | ☑ | 03.12.2026 |
| AP25 | Modellvergleich TF3 auf 100.000 Fragen (D43 Teil A) | ☑ | 04.12.2026: Sieger K8; Zusatzprüfung nur am Titel berichtet |
| AP26 | Hauptlauf TF3 auf allen Fragen (D43 Teil B) | ☐ | |
| AP27 | Auswertung TF3, Abbildungen, Texte | ☐ | |
