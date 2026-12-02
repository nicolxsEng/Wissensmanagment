# Plan: TF3 vollständig beantworten (Themen und KI als Thema)

*2. Fassung 01.12.2026 nach kritischer Prüfung und dem Hinweis der Betreuerin („etwas Moderneres als BERTopic“). **Freigegeben und als D37 festgelegt (01.12.2026)**, mit den Empfehlungen aus Abschnitt 6 (Qwen3-Embedding, FASTopic, Ausreißer als eigene Kategorie, keine Antworttexte). Verbindlich ist D37 in `docs/entscheidungen.md`.*

**TF3:** Welche Themen prägen die Fragen, und wie oft ist KI selbst das Thema?
Gemessen werden die Themen der Fragetitel, der Anteil der Fragen mit KI-Tags und die Länge der Fragetexte.

Vorgaben:
- Die Professorin will auf jeden Fall eine Themenanalyse.
- Modelle möglichst aus dem, was im Projekt und in der Literatur schon verwendet wird. Die Betreuerin regt an, statt BERTopic etwas Neueres zu prüfen (Abschnitt 3).
- Analysiert werden immer **alle** Fragen, keine Stichprobe.

## 1 Was schon umgesetzt ist

| Teil | umgesetzt? | Datengrundlage | Ergebnis 2022 → 2024 | Lücke |
|---|---|---|---|---|
| Textlänge | ja | **alle Fragen** | 426 → 589 Zeichen (+38 %), über dem Trend | keine |
| KI-Tags (26 Tags) | ja | **alle Fragen** | 0,1 % → 0,7 % (2026: 1,8 %) | misst KI nur über Tags |
| KI im Fragetext (AP15) | **nein** | – | – | fehlt ganz |
| Themen der Fragetitel (AP11) | ja, aber nur als Hinweis | **nur 10.584 Titel** (882 je Jahr, 0,8 % aller Fragen) | 1 von 30 Themen bestätigt | Stichprobe; Prüfung nicht bestanden |
| Antworttexte | nicht vorhanden | `answers.parquet` enthält keine Texte (1.628.815 Antworten 2015–2026) | – | siehe Abschnitt 6 |

Bei TF1 und TF2 ist die Vorgabe „alles“ schon erfüllt:
- TF1 nutzt alle Fragen und alle Antworten im 7-Tage-Fenster.
- TF2 nutzt alle Fragen, über Tags und seit D36 auch über den Text.
- Nur die Lernvorlage (630 Fragen) und die Prüfungen arbeiten mit Stichproben. Das ist bei diesen Schritten nicht anders möglich.

## 2 Warum die bisherige Themenanalyse nicht bestanden hat

Das zeigt der Lauf vom 18.11.2026 (`results/topics/modell_bertopic.json`, `themen.md`):

1. **Stichprobe zu klein:** Es wurden nur 882 Titel je Jahr verwendet. Das war die Zahl der Fragen 2026, damit jedes Jahr gleich viel zählt.
2. **42 % Ausreißer wurden einem Thema zugeschoben (D19).** Diese Titel passen kaum zu ihrem Thema. Unter den 10 zufälligen Prüftiteln eines Themas waren deshalb meist mehrere unpassende, die mittlere Passung lag bei 22 %.
3. **Die natürlich gefundenen Gruppen wurden auf 30 Themen zusammengelegt.** Ein Testlauf am 01.12. (100.000 Titel, Mindestgröße 0,1 %) fand ≈ 130 natürliche Gruppen. Das Zusammenlegen ergibt breite, gemischte Themen, deren Namen aber eng sind. Beispiel: T02 heißt „Azure DevOps CI/CD pipelines“, seine Schlüsselwörter sind aber `docker`, `container`.

Prompts und Prüfregel waren **nicht** das Problem. Sie bleiben unverändert (D27). Auch **BERTopic selbst war nicht die Ursache**, sondern der Aufbau drumherum.

## 3 Modellwahl

### 3.1 Ist „etwas Moderneres als BERTopic“ sinnvoll?

**Teilweise.** BERTopic ist ein Baukasten aus vier Teilen: Vektormodell, Verdichtung (UMAP), Gruppierung (HDBSCAN) und Beschreibung der Themen.
Veraltet ist in unserem Aufbau vor allem **das Vektormodell all-MiniLM-L6-v2 (2021)**. BERTopic als Verfahren ist in der Stack-Overflow-Forschung 2024–2026 weiter der Standard, auch für vor/nach ChatGPT (Han et al. 2026; Niculae 2024; Studie zu Entwickler-Problemen mit LLMs 2024; „Stack Overflow Is Not Dead Yet“ 2025). Das hält die Ergebnisse vergleichbar.

Geprüfte Alternativen:

| Verfahren | Jahr | Was es macht | Auf allen 1,29 Mio. Titeln machbar? | Bewertung |
|---|---|---|---|---|
| **TopicGPT** (Pham et al., NAACL 2024) | 2024 | Ein LLM erfindet Themen und ordnet **jede Frage per Prompt** zu | **Nein.** Gemessen im Projekt: Qwen 1,8–3,7 s, Phi-4 4,6–7,9 s je Anfrage. 1,29 Mio. Titel ≈ 27–118 Tage je Modell; selbst mit 20 Titeln je Anfrage > 1 Woche. Nur auf Stichprobe möglich | widerspricht „immer alles“; schwer reproduzierbar |
| **FASTopic** (Wu et al., NeurIPS 2024) | 2024 | Themen aus Vektoren über Optimal Transport, ordnet alle Titel zu, schnell und stabil | ja (Laufzeit vorher testen) | **als Gegenprobe** statt LDA |
| **Turftopic S³ / KeyNMF** (Kardos et al., 2025) | 2025 | Themen als Achsen im Vektorraum (S³) bzw. NMF auf Schlüsselwörtern | ja | möglich, in der SO-Literatur bisher kaum genutzt |
| LDA | 2003 | klassisches Wort-Modell | ja | **schwach bei kurzen Texten** (Titel ≈ 8 Wörter), deshalb nicht mehr empfohlen |
| **BERTopic mit neuem Vektormodell** | 2022 / 2025 | wie bisher, nur besseres Vektormodell | ja (≈ 1–2 h statt 8 min, geschätzt) | **Empfehlung Hauptmessung** |

Den „modernen“ LLM-Teil haben wir schon: Qwen benennt die Themen, Qwen und Phi-4 prüfen sie (D27). Das ist genau der Teil, den neuere Arbeiten mit BERTopic kombinieren.

### 3.2 Empfohlene Modelle

| Schritt | Modell | im Projekt | Quelle |
|---|---|---|---|
| Titel in Vektoren (Haupt) | **Qwen3-Embedding-0.6B** (Alibaba, Juni 2025, Apache 2.0, lokal) | gleiche Modellfamilie wie Qwen3.5-9B | Zhang et al. (2025, arXiv 2506.05176) ○; Werte auf dem MTEB-Leaderboard vor dem Lauf nachsehen und eintragen |
| Titel in Vektoren (Gegenprobe) | all-MiniLM-L6-v2, gleiche Revision `1110a24…` | AP11 | Grootendorst (2022) ○ |
| Themen bilden | **BERTopic** 0.17.4 (UMAP, HDBSCAN, c-TF-IDF, KeyBERTInspired), Einstellungen wie AP11 bis auf Abschnitt 4 | AP11 | Han et al. (2026) ✔; Niculae (2024) ○ |
| Gegenprobe Verfahren | **FASTopic** mit denselben Vektoren und derselben Themenzahl | neu | Wu et al. (NeurIPS 2024) ○ |
| Themen benennen | Qwen3.5-9B, Prompt `themen_namen` v1 | AP11, D27 | Han et al. (2026) |
| Themen prüfen | Qwen3.5-9B + Phi-4 14B, Prompt `themen_check` v1, je 10 Titel, bestanden bei ≥ 8/10 | AP11, D27 | Chang et al. (2009) ○ |
| Treffer „KI im Text“ prüfen | Qwen3.5-9B + Phi-4 14B, Prüfmodell Ministral 3 14B | D30 | wie D30 |

Neu sind damit **zwei Bausteine**: ein Vektormodell (aus der schon genutzten Qwen-Familie) und FASTopic als Gegenprobe. Alles läuft lokal.
Alternative zum Vektormodell: EmbeddingGemma-300M (Google, 2025), kleiner und schneller, aber andere Modellfamilie.

## 4 Ablauf (Vorschlag für D37, vor dem Lauf festgelegt)

**0 Vorab festlegen** (bevor irgendein Thema angesehen wird)
- Alle Einstellungen, Wortlisten, Prompts und Schwellen stehen in D37, bevor der Lauf startet.
- Ein Machbarkeitstest auf 300.000 Titeln misst **nur Laufzeit und Speicher**; Themen und Prüfergebnisse werden dabei nicht angesehen.
- **Ehrlich benennen:** D28 hatte „keine weitere Runde“ festgelegt. Dieser Lauf ist eine neue Runde nach einem bekannten Misserfolg. Begründung: Vorgabe „alle Fragen“ und Wunsch der Betreuerin. Der alte Lauf bleibt vollständig berichtet. **Dies ist der letzte Lauf**; das Ergebnis wird berichtet, wie es ausfällt, und es wird nicht zwischen Varianten nach dem Ergebnis gewählt.

**A Themen auf allen Titeln**
1. **Eingabe:** die Titel **aller 1.291.695 klassischen Fragen 2015–2026**.
2. **Vektoren:** Qwen3-Embedding-0.6B (Haupt) und all-MiniLM-L6-v2 (Gegenprobe), beide auf der Apple-GPU.
3. **BERTopic** mit zwei vorab begründeten Änderungen gegenüber D19/D28:
   - **Keine Zusammenlegung auf 30 Themen.** `min_cluster_size` = 0,05 % der Titel (646). `min_samples` = 10 wird ausdrücklich gesetzt (sonst gleich `min_cluster_size`, das wäre sehr langsam und anders als in AP11, wo beide 10 waren).
   - **Ausreißer bleiben „ohne klares Thema“** und werden mitgezählt.
     D19 hatte das abgelehnt, weil die Themen sonst „künstlich rein“ wirken. Deshalb wird neben der Bestehensquote immer die **Abdeckung** berichtet (Anteil der Fragen mit Thema, je Jahr). Die alte Zuordnung (D19) läuft als Gegenprobe, auch durch die Prüfung.
4. **Zeit-Ungleichgewicht:** 94 % der Titel stammen aus 2015–2022, nur 81.597 (6 %) aus 2023–2026. Ein Modell auf allen Titeln richtet sich deshalb nach der Zeit vor ChatGPT. Zwei Gegenmaßnahmen:
   - Abdeckung je Jahr berichten. Steigt der Ausreißer-Anteil nach 2022 deutlich, findet das Modell neue Themen schlecht.
   - **Zweites Modell nur auf allen 81.597 Fragen 2023–2026** (wieder alle, keine Stichprobe). Es zeigt, welche Themen nach ChatGPT entstehen; Zuordnung zu den Hauptthemen über die Vektoren.
5. **Benennen und prüfen** wie D27, Prompts unverändert. Die 5 typischen Titel und die 10 Prüftitel sind getrennt (wie im Code schon umgesetzt) und kommen nur aus den Fragen des Themas.
   **Kriterium unverändert:** ≥ 80 % der Themen bestanden, dann Hauptmessung, sonst nur Hinweis.
6. **Anteile je Thema und Jahr**, gezählt über alle Fragen:
   - Vergleich 2022 → 2024 (wie TF1/TF2) und Mittel 2015–2022 gegen 2023–2026.
   - Gewinner/Verlierer nur unter Themen mit **mindestens 0,5 % Anteil** 2022 oder 2024 (bei ≈ 200 Themen sonst Zufallsfunde bei kleinen Themen).
   - Anteile, nicht Zahlen: Ein steigender Anteil heißt nicht „mehr Fragen“, weil die Gesamtzahl um 78 % fällt.
   - 2025 (5.221) und 2026 (882 Fragen) nur beschreibend, zu wenige Fragen je Thema.
7. **Gegenproben:** FASTopic (gleiche Vektoren, gleiche Themenzahl) und BERTopic mit MiniLM. Berichtet wird, ob die größten Gewinner und Verlierer übereinstimmen.
8. **Stabilität:** zweiter BERTopic-Lauf mit anderem Seed, Übereinstimmung als ARI. Nur berichtet, ohne vorab festgelegte Wertung.
9. **Darstellung:** Für Abbildungen die 15 größten Themen und die 10 größten Gewinner/Verlierer; die Tabelle enthält alle Themen.

**B KI als Thema auf allen Fragen** (drei Messungen)
1. **KI-Tags:** schon fertig (26 Tags).
2. **KI im Titel oder Text (AP15):**
   - Wortliste `config/ai_mentions.txt` mit Wortgrenzen, **vor dem Lauf festgelegt**. Nur eindeutige Begriffe (z. B. ChatGPT, GPT-4, GPT-3.5, OpenAI, LLM, „large language model“, „GitHub Copilot“, „Claude AI“, „Google Gemini“).
     Mehrdeutige Begriffe allein zählen nicht: `GPT` (auch GUID-Partitionstabelle), `Gemini` (Protokoll, Börse), `Claude` (Vorname), `AI` (Spiele-KI), `Copilot` (auch Microsoft-Produkte vor 2021).
   - Treffer vor Ende 2022 dienen als **Rauschen-Basis**: Dort kann es noch kaum ChatGPT-Bezüge geben.
   - Prüfung: **alle Treffer** bewerten Qwen und Phi-4 (vermutlich wenige Tausend, ≈ 1 Nacht), statt nur 100. Ministral prüft 100 zufällige Konsensfälle (wie D30).
   - Drei Klassen statt zwei: **KI ist das Thema** (z. B. OpenAI-API), **KI als Hilfsquelle** („ChatGPT gave me this code“), **nur erwähnt**. Dafür ist ein neuer Prompt `ki_erwaehnung` v1 nötig, vor dem Lauf festgelegt.
3. **KI-Themen im Themenmodell:** Anteil der Fragen in Themen, deren Name beide Modelle als KI-Thema einstufen (neuer Prompt `ki_thema` v1, vor dem Lauf festgelegt).

**C Ergebnisse**
- Abbildungen:
  - F19 (Themen × Jahre) und F20 (Gewinner/Verlierer) neu, auf allen Fragen.
  - **F22** neu: KI im Text, drei Klassen.
  - F18 bekommt zusätzlich die Linie „KI im Text“.
- Tabellen: T8 neu (alle Themen), dazu eine neue Tabelle KI-Messungen.
- Zahlen und Doku: `kennzahlen.json`, `ergebnisse.md`, `UEBERBLICK.md`.
- Protokolle: D37 in `entscheidungen.md`, neue Zeilen in `ki_einsatz.md` (nichts löschen). Der alte Lauf aus AP11 bleibt dokumentiert.
- Neues Skript `scripts/20_topics_all.py`, AP11 bleibt unverändert.

## 5 Aufwand

| Schritt | Rechenzeit (geschätzt) |
|---|---|
| Machbarkeitstest (300.000 Titel) | ≈ 15 min |
| Vektoren: Qwen3-Embedding / MiniLM | ≈ 1–2 h (geschätzt) / 8 min (gemessen) |
| UMAP + HDBSCAN, 2 Vektormodelle + 2. Seed + Modell 2023–2026 | ≈ 1–3 h (Test: 100.000 Titel in 42 s; HDBSCAN wächst schneller als linear) |
| FASTopic | ≈ 30–60 min (vorher testen) |
| Benennen und prüfen (≈ 150–250 Themen × 21 Anfragen, Haupt + Gegenprobe Zuordnung) | ≈ 2–3 h |
| KI im Text: Suche + alle Treffer prüfen | ≈ 5 min + ≈ 1 Nacht |
| **Gesamt** | **≈ 1–1,5 Tage**, im Hintergrund |

**Machbarkeitstest 01.12.2026** (nur Laufzeit und Speicher): Qwen3-Embedding mit Anweisung 53 Titel/s → alle Titel ≈ 6,8 h; UMAP + HDBSCAN 300.000 Titel in 2,5 min (< 5 GB); FASTopic läuft auf der Apple-GPU. Bei 300.000 Titeln entstanden ≈ 330 Gruppen, also eher 300–400 Themen als 150–250; Benennen und Prüfen dauert dann ≈ 6–7 h je Satz (Haupt, Zuordnung, 2023–2026). Die Wortliste trifft 1.439 Fragen (Prüfung ≈ 4–5 h). **Neue Schätzung gesamt: ≈ 1,5–2 Tage.**

Speicher: 1,29 Mio. × 1.024 Werte (Qwen3-Embedding) ≈ 5,3 GB, passt in 24 GB.

## 6 Offene Entscheidungen

1. **Vektormodell:** Qwen3-Embedding-0.6B (gleiche Familie wie Qwen3.5, Empfehlung) oder EmbeddingGemma-300M (schneller)? MiniLM läuft in jedem Fall als Gegenprobe mit.
2. **Gegenprobe Verfahren:** FASTopic (neu, NeurIPS 2024, Empfehlung) statt LDA. LDA ist auf kurzen Titeln schwach.
3. **Ausreißer:** als „ohne klares Thema“ zählen, mit Abdeckung berichtet (Empfehlung); alte Zuordnung als Gegenprobe.
4. **Antworten:** Die Antworttexte liegen nicht vor. Nachladen über die API ≈ 16.300 Anfragen ≈ 2 Tage. TF3 fragt nach den Fragen. *Empfehlung: nicht nachladen, die Grenze im Paper nennen.*

## 7 Risiken

- **Neue Runde nach Misserfolg** (Abschnitt 4.0): nur vertretbar, weil alles vorab festgelegt ist, der alte Lauf berichtet bleibt und es keine weitere Runde gibt.
- **Das Kriterium (≥ 80 %) kann wieder verfehlt werden.** Dann werden die Themen vollständig, aber als „Hinweis“ berichtet. Das Kriterium wird nicht gesenkt.
- **Reinere Themen durch weggelassene Ausreißer:** Bestehensquote nur zusammen mit der Abdeckung lesen.
- **Neue KI-Themen sind klein** (6 % der Fragen nach 2022). Deshalb das eigene Modell 2023–2026 und die direkte Messung „KI im Text“.
- **Laufzeit des neuen Vektormodells und von HDBSCAN ist geschätzt.** Der Machbarkeitstest klärt das vor D37.
- **Alle Prüfungen sind Modellurteile**, keine menschlichen (D30).

## 8 Quellen (neu in dieser Fassung)

- Pham et al. (2024): TopicGPT. NAACL 2024, https://aclanthology.org/2024.naacl-long.164 ✔
- Wu et al. (2024): FASTopic. NeurIPS 2024 ○
- Kardos et al. (2025): Turftopic. ○
- Zhang et al. (2025): Qwen3 Embedding, arXiv 2506.05176 ○
- Vera et al. (2025): EmbeddingGemma, arXiv 2509.20354 ○
- „Stack Overflow Is Not Dead Yet: Crowd Answers Still Matter“ (2025), arXiv 2509.05879 ✔ (BERTopic auf SO vor/nach ChatGPT)
- „LLMs Struggle to Describe the Haystack without Human Help“ (2025), arXiv 2502.14748 ✔ (Grenzen reiner LLM-Themen auf großen Korpora)
