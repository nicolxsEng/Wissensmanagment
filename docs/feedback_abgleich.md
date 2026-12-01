# Abgleich mit dem Feedback der Betreuerin (Stand 29.11.2026)

> **Umsetzungsstand 29.11.2026:** Maßnahmen 1–4 aus Abschnitt 6 sind umgesetzt (D34): Forschungsfrage ohne Leonardi, TF2 in absoluten Zahlen/Anteilen/Veränderung in % (F08, F10–F14, T6), keine Log-Skalen in Hauptabbildungen, T0 „Datengrundlage“, Quellenspalte im Entscheidungsprotokoll. Maßnahme 5 ist am 30.11.2026 umgesetzt (D35, Details unten in 3.4). Seit 01.12.2026 sind beide Text-Klassifikatoren auf **alle** 1.291.695 klassischen Fragen 2015–2026 angewendet; die Zahlen sind gezählt statt hochgerechnet (D36, T7c). Offen: 6 (menschlicher Goldstandard).

Grundlage: Mitschrift des Feedbacks, die geänderte Forschungsfrage (ohne Leonardi-Teil), `plan.md`,
`docs/entscheidungen.md` (D01–D33) und alle Ergebnisse in `results/`, `figures/` und `tables/`.
Bewertet wird je Punkt: **umgesetzt?**, **richtig umgesetzt?** und **ginge es besser?**

Legende Quellen: ✔ = in dieser Sitzung am Original bzw. Verlag/arXiv/PMC geprüft; ○ = bekannte
Standardquelle, vor dem Zitieren im Paper noch am Original prüfen.

---

## 0 Kurzfazit

| Feedback-Punkt | Stand | Was fehlt / was besser wäre |
|---|---|---|
| Datenverteilung sauber dokumentieren | **teilweise** | Es gibt T1, F01 und Datenprotokoll, aber keine eine Tabelle „Datengrundlage je Jahr“ mit allen Fallzahlen (Fragen, Antworten, Stichproben, Gruppen absolut) |
| Skalen ohne Framing, nur „was wirklich passiert“ | **nicht erfüllt** | Die Hauptabbildung zu TF2 (F08) ist ein Index 2022 = 100; mehrere Abbildungen nutzen Log-Skalen. In absoluten Zahlen schrumpfen **beide** Gruppen stark; der Index U = 128 kann wie Wachstum gelesen werden |
| Modell trainieren, am besten LLM, Text **und** Tags | **teilweise** | Es gibt ein trainiertes Modell (SetFit auf LLM-Labels), aber nur auf dem **Text**; Tags werden getrennt und nur auf Tag-Ebene eingeordnet. Eine Einordnung je Frage aus Text **und** Tags fehlt |
| Wie lösen andere Paper das Klassifikationsproblem? | **fehlt im Projekt** | Abschnitt 4 unten liefert die Übersicht (13 Arbeiten) |
| Zu jeder Entscheidung eine Quelle | **nicht erfüllt** | Nur D23/D30 (Pangakis 2023, Törnberg 2024) und die Modellwahl haben Quellen. Abschnitt 5 ordnet jeder Entscheidung eine Quelle zu oder sagt, dass es keine gibt |
| Forschungsfrage ohne Leonardi beantwortbar? | **ja, mit Grenzen** | Umfang und Antwortverhalten klar; Anteil Grundlagen/Umgebung beantwortbar, aber mit schwacher Messung; Inhalte nur teilweise (Themen nur Hinweis). AP14 verliert seine Begründung |

**Wichtigste Empfehlung:** (1) TF2 mit absoluten Zahlen und echten Anteilen statt Index darstellen,
(2) eine Einordnung **je Frage aus Text + Tags** als Hauptmessung von TF2 einführen und sauber
dokumentieren, (3) einen kleinen menschlichen Goldstandard einplanen (oder D30 von der Betreuerin
ausdrücklich bestätigen lassen), (4) Quellenmatrix in `entscheidungen.md` übernehmen.

---

## 1 Forschungsfrage (neu) und ob sie beantwortbar ist

> Wie haben sich Umfang, Antwortverhalten und Inhalte der Fragen auf Stack Overflow im langfristigen
> Verlauf vor ChatGPT und in den Jahren danach verändert, insbesondere der Anteil von Grundlagen- und
> Umgebungsfragen?

| Teil | Antwort aus den Daten (2022 → 2024, Oktober) | Belastbarkeit |
|---|---|---|
| **Umfang** | 105.739 → 23.161 Fragen (−78,1 %), 2026: 949; Abweichung vom Trend 2015–2022: −50 % (2023), −76 % (2024) | **hoch**: Vollerhebung, Datenprüfung 20/20 erklärt, Neulauf bitgleich |
| **Antwortverhalten** | unbeantwortet 27,5 % → 32,0 %; Antwort in 24 h 64,4 % → 55,8 %; akzeptiert 38,0 % → 33,0 %; Wartezeit-Median 0,9 → 2,6 h; alle außerhalb des Vorhersageintervalls; Gegenprobe Score ≥ 1 gleiche Richtung | **hoch** (7-Tage-Fenster; heutige Löschungen als Grenze) |
| **Inhalte** | Textlänge ohne Code 426 → 589 Zeichen (+38 %); KI-Tags 0,1 % → 0,7 % (2026: 1,8 %); Themen: nur 1 von 30 bestätigt | Textlänge/KI-Tags **hoch**; Themen **nur Hinweis** |
| **Anteil Grundlagen/Umgebung** | Tags: Grundlagen 53,0 % → 44,4 %, Umgebung 6,7 % → 8,6 % aller Fragen; absolut G 56.056 → 10.282 (−81,7 %), U 7.110 → 1.996 (−71,9 %). Text (SetFit, korrigiert): U 27,6 % → 48,5 %; hochgerechnet G −84 %, U −62 % | **mittel**: Richtung in allen Varianten gleich (4 Tag-Varianten, Text), aber κ der Kodiermodelle nur 0,22 (Tags) bzw. 0,55 (Fragen), Umgebung nur 14 Tags, kein menschlicher Goldstandard |

**Urteil:** Die Forschungsfrage ist als **beschreibende** Frage beantwortbar und im Wesentlichen
beantwortet. Die Kernaussage zu TF2 lautet ehrlich formuliert: *Beide Gruppen schrumpfen stark;
Umgebungsfragen schrumpfen weniger stark als Grundlagenfragen, ihr Anteil an allen Fragen steigt
deshalb.* Der schwächste Punkt ist die **Messung** von Grundlagen/Umgebung, nicht die Datenbasis.
Genau dort setzen die Empfehlungen in Abschnitt 3 an.

**Folgen der Streichung des Leonardi-Teils:**

- AP14 (sichtbare Antwortende) war mit Leonardi begründet (D11, `plan.md` AP14). Ohne Leonardi bleibt
  davon nur, was zu „Antwortverhalten“ gehört: **A1 Zahl der Antwortenden** und **Antwortende je 100
  Fragen**. „Erkennbare Expert:innen“ (A3), „Kontinuität“ (A5, Personen über Jahre verfolgt) und die
  Deutung „wer weiß was“ passen nicht mehr. Die Betreuerin hat gerade die Personen-Längsschnitt-Deutung
  als nicht zeigbar eingestuft → A3/A5 aus dem Hauptteil nehmen (höchstens Anhang), F23 streichen
  oder in den Anhang.
- Zu ändern: D11 (Begründung), `plan.md` (Kurzfassung, AP14, Abschnitt 11 Punkt 7, Abschnitt 14
  Kapitel 2a), `docs/ki_einsatz.md` Zeile „Theorie (Leonardi)“, `results/ergebnisse.md` (Abschnitt
  Antwortende), Gliederung (Kapitel 2a entfällt oder wird zu „Stack Overflow als öffentlicher
  Wissensaustausch“).

---

## 2 Datenverteilung und Darstellung (Feedback 1 und 2)

### 2.1 Datenverteilung

Vorhanden: T1 (Fragen je Oktober, neue Typen, Kennzahlen), F01 (Fragen je Oktober, linear),
`results/logs/build_dataset.md` (Abgleich mit API-Zählabfragen), `results/checks.md`.

Fehlt für ein „sehr sauberes“ Kapitel 3a – Vorschlag **neue Tabelle T0 „Datengrundlage je Oktober“**:

| Spalte | Quelle |
|---|---|
| Fragen gesamt, davon klassisch, davon neue Typen | `metrics_yearly.csv` |
| Antworten gesamt, davon im 7-Tage-Fenster, ohne Konto | `answers.parquet`, `answerers_yearly.csv` |
| Fragen mit Score ≥ 1 (Gegenprobe) | `metrics_yearly.csv` |
| Fragen mit ≥ 1 Grundlagen-Tag / Umgebungs-Tag / beiden / keinem (**absolut**) | `group_index.csv` |
| Stichproben: LLM-kodiert (50/Jahr), klassifiziert (2.000/Jahr, 2026 alle), Themen (882/Jahr) | Skripte AP06, AP10, AP11 |
| Download-Datum je Jahr | Datenprotokoll |

Dazu im Text: Verteilung der Tags je Frage, Anteil geschlossener Fragen, und dass ältere Jahre durch
Löschungen stärker bereinigt sind (Score-≥-1-Gegenprobe).

### 2.2 Skalen und Framing – Prüfung jeder Abbildung

Maßstab der Betreuerin: zeigen, was tatsächlich passiert (absolute Werte, echte Anteile), keine
normalisierten Größen als Hauptaussage; Prozentunterschiede sind für **Vergleiche** in Ordnung.

| Abb. | Jetzt | Problem | Vorschlag |
|---|---|---|---|
| F01 | Fragen linear + kleines Log-Feld | Log-Feld unauffällig, ok | lassen; Log-Feld nur, wenn nötig, um 2025/2026 zu sehen |
| F02 | Fragen gegen Trend, **Log-Skala** | Log staucht den Rückgang optisch (−78 % sieht klein aus) | **linear** mit zurückgerechneter Trendlinie; Log nur Anhang |
| F03 | Antwortverhalten, linear, ab 0 | gut | lassen |
| F04 | Abweichung vom Trend in % | modellbasiert, aber ein Vergleich → zulässig | lassen, klar als „gegen Fortschreibung“ beschriften |
| F06 | Verteilungsfunktion, Log-x | Wartezeiten sind schief; Log-x ist üblich | lassen, im Text begründen |
| F07 | Antwortende, Log-Skala | Log | linear; nur A1 im Hauptteil (s. Abschnitt 1) |
| **F08** | **Index 2022 = 100 je Gruppe (Hauptabbildung TF2)** | **normalisiert; U = 128 wirkt wie Wachstum, obwohl U-Fragen um 72 % fallen** | **ersetzen**: Feld 1 absolute Fragen je Gruppe (linear), Feld 2 Anteil an allen Fragen in % (bisher F09); Vergleich als Veränderung in % (G −82 %, U −72 %) |
| F09 | Anteile in % | echte Größe | **in den Hauptteil** |
| F10 | Permutationstest des Index-Abstands | testet normalisierte Größe | auf **Differenz der prozentualen Veränderung** (U − G in Prozentpunkten) umstellen; inhaltlich gleichwertig, aber direkt lesbar |
| F11/F12 | Behaltensquote je Tag, Log | Verhältnis + Log | Anhang; im Text nur Median der Veränderung in % je Gruppe |
| F13 | Robustheit, Index-Abstand | wie F10 | auf Veränderung in % umstellen |
| F14 | Textanteile in % + **Index Tags gegen Text** | rechtes Feld normalisiert | rechtes Feld durch Anteile (Tags vs. Text) ersetzen |
| F16 | geschlossen je Gruppe, % | ok (Anhang) | lassen |
| F17 | Textlänge, linear | gut | lassen |
| F18 | KI-Tags, % | gut | lassen; absolute Zahl daneben nennen |
| F19/F20 | Themen, % / Pp. | gut gekennzeichnet | lassen (nur Hinweis) |
| F21 | Ränge | ok (optional) | Anhang |
| **F23** | **Index + Log-Skala** (doppelt transformiert) | stärkstes Framing-Risiko | streichen (Leonardi-Teil entfällt) oder absolute Zahlen je Gruppe im Anhang |

Tabellen: T6 nennt Index und Index-Abstand → um **absolute Zahlen** und **Veränderung in %** je Gruppe
ergänzen und den Index nachrangig machen. T10 entsprechend kürzen (Abschnitt 1).

Quelle für diese Haltung: Lin, Lucas & Shmueli (2013) ○ zu Effektgrößen statt p-Werten bei großen
Daten; Darstellung ohne irreführende Achsen: Tufte (1983) ○ („lie factor“), Cairo (2019) ○.

---

## 3 Klassifikation: Tags oder Text? (Feedback 3)

### 3.1 Was jetzt umgesetzt ist

| Ebene | Wer ordnet ein | Eingabe | Güte | Rolle |
|---|---|---|---|---|
| **Tag** (269 Tags) | Qwen3.5-9B + Phi-4, Konsens; Prüfung Ministral 3 | Tag-Name + Wiki-Auszug | κ Modelle 0,22; Prüfmodell κ 0,85 auf Konsens | **Hauptmessung TF2** (Frage zählt zur Gruppe, wenn sie einen Gruppen-Tag trägt) |
| **Frage** (600 + 30) | Qwen + Phi, Konsens; Prüfung Ministral | Titel + Text + Code-Auszug, **ohne Tags** | κ Modelle 0,55; Prüfmodell κ 0,82 | Referenz für den Klassifikator |
| **Frage** (22.829) | SetFit (mpnet), trainiert auf 335 Konsensfragen | Titel + Text + Code, **ohne Tags** | Macro-F1 0,76 [0,56; 0,94] gegen Modellkonsens (121 Testfragen) | Gegenprobe TF2 ohne Tags |

Die Trennung war Absicht (zwei unabhängige Messwege, die sich gegenseitig prüfen). Das Feedback zielt
aber auf **eine** saubere Hauptmessung je Frage, die alle Information nutzt.

### 3.2 Bewertung

- **Tags allein** sind grob: Eine Frage mit Tag `python` kann eine Installationsfrage sein, eine mit
  `docker` eine reine Syntaxfrage. Die Gruppe Umgebung besteht nur aus 14 Tags (6,7 % aller Fragen
  2022), weil die Kodiermodelle sich selten einig waren. Vorbild für Tag-Gruppen gibt es (Burtch et al.
  2024 ✔: 50 häufigste Tags; del Rio-Chanona et al. 2024 ✔: 69 Sprach-Tags), dort sind die Tags aber
  Themen, nicht eine inhaltliche Eigenschaft wie „Umgebungsbezug“.
- **Text allein** übersieht, was die Fragenden selbst als Kontext angeben (Tags `azure`, `docker`).
  Die Text-Klassifikation zeigt einen viel größeren Umgebungsanteil (≈ 28 % statt 7 %) – die beiden
  Messungen messen also nicht dasselbe Konstrukt.
- **Text + Tags je Frage** entspricht dem, was in der SO-Forschung üblich ist (Post2Vec, Xu et al.
  2021 ✔; PTM4Tag, He et al. 2022 ✔: Titel, Beschreibung, Code) und dem, was ein Mensch beim Lesen
  sieht. Für die Klassifikation ist ein **trainiertes** kleines Modell meist besser als ein LLM ohne
  Training (Ziems et al. 2024 ✔; „Skill over Scale“, arXiv 2306.03268 ✔: BERT-Modelle schlagen GPT-4
  bei vier SO-Aufgaben). Das stützt „LLM labelt, kleines Modell wird trainiert“ – also den jetzigen
  Aufbau, aber mit Tags in der Eingabe.

### 3.3 Vorschlag (würde D34)

1. **Neue Referenz je Frage mit Text + Tags:** dieselben 600 Stichprobenfragen + 30 Kalibrierungsfragen,
   Leitfaden Fragen v0.3: Tags werden gezeigt und ausdrücklich als Kontext genutzt; Prompt nur an den 30
   Kalibrierungsfragen schärfen; Qwen + Phi kodieren, Ministral prüft (wie D29/D30).
   Aufwand: ≈ 630 × 3 Modelle × ≈ 10 s ≈ 5–6 h Rechenzeit im Hintergrund.
2. **Klassifikator trainieren** auf den Konsensfragen, Eingabe `Tags: … | Titel | Text | Code`; Kandidaten
   vorab festlegen: SetFit (mpnet) mit Tags, SetFit ohne Tags (bisher), Tag-Regel (Frage hat G/U-Tag),
   LLM direkt (Qwen zero-shot) – Auswahl nach Macro-F1 auf **neuer** gesperrter Testmenge (eigene
   Sperrdatei; die alte bleibt unangetastet).
   Optional „LLM trainieren“ im engeren Sinn: Feinabstimmung (LoRA) eines kleinen Modells lokal –
   aufwendiger, Nutzen gegenüber SetFit unklar; nur wenn Zeit bleibt.
3. **Hauptmessung TF2 = Anteil und Anzahl je Frage aus dem Klassifikator** (2.000 Fragen/Jahr,
   korrigiert nach Forman 2008 ✔), Tag-Gruppen werden Gegenprobe. Löst auch das 14-Tag-Problem.
4. **Menschlicher Goldstandard (dringend empfohlen):** 100–150 Fragen blind von beiden Autor:innen
   (≈ 1,5 h je Person). Alle Leitfäden zur LLM-Annotation verlangen das (Pangakis et al. 2023 ✔;
   Törnberg 2024 ✔), und die direkt vergleichbare Studie hat einen (Han et al. 2026 ✔: Qwen3-30B als
   Annotator, 324 Fragen von vier Personen gelabelt, 124 einstimmige als Goldstandard). D30 („keine
   menschliche Prüfung“) wurde mit der Betreuerin abgesprochen – das Feedback „sauber, nachvollziehbar“
   spricht dafür, das beim Coaching noch einmal ausdrücklich zu klären.

---

### 3.4 Ergebnis der Umsetzung (D35, 30.11.2026)

Der alte Weg bleibt unverändert und abrufbar: Tag-Gruppen (`results/groups.md`, F08–F13, T6) und
Text-Klassifikator ohne Tags (`results/classify/bericht.md`, F14, T7). Der neue Weg liegt getrennt in
`results/classify_tags/` (eigene Sperrdatei), `scripts/18_text_tags.py`, F24 und T7b.

| Schritt | Ergebnis |
|---|---|
| Referenz mit Tags (Qwen + Phi-4, 600 Fragen) | κ = 0,59 [0,52; 0,65] (ohne Tags 0,55), Konsens 477 |
| Prüfmodell Ministral 3 (100 Fragen) | κ = 0,90 → bestätigt (Kriterium ≥ 0,61 erfüllt) |
| Klassifikator, gesperrte Testmenge (123 Fragen, je einmal) | SetFit ohne Tags 0,60; SetFit mit Tags 0,60; TF-IDF 0,55; Tag-Regel 0,40 |
| Kriterium Macro-F1 ≥ 0,70 | **verfehlt** → nach Regel nur Gegenprobe |
| Warum verfehlt | keine der 3 S-Testfragen erkannt (F1 S = 0); nur G/U: 0,91 |
| Anteil Umgebung roh 2022 → 2024 | D35: 28 % → 43 %; AP10: 33 % → 49 %; Tag-Gruppen: Anteil steigt ebenfalls |
| Hochgerechnet 2022 → 2024 | G −83 %, U −67 %, Differenz +15,7 Pp. (Tag-Gruppen +9,7 Pp.) |
| **Alle Fragen gezählt (D36, 01.12.2026)** | D35: G 76.483 → 13.619 (−82 %), U 28.546 → 9.424 (−67 %), Differenz +15,2 Pp.; Anteil Umgebung 27 % → 41 %. AP10: G −83 %, U −67 % (korrigiert −84 % / −61 %), Umgebung 31 % → 46 %. Wiedergabe der neu trainierten Modelle 98,2 % / 98,9 % |

Was man daraus lernt:

- **Die Referenz wird mit Tags klarer:** Die Modelle stimmen etwas besser überein (0,59 statt 0,55),
  das Prüfmodell bestätigt den Konsens deutlich (0,90 statt 0,82).
- **Tags in der Eingabe des Klassifikators bringen nichts:** SetFit mit und ohne Tags liegen gleich auf.
  Das passt zu Xu et al. (2021) und He et al. (2022): Tags sind im Text meist schon „enthalten“.
- **Die Tag-Regel allein ist deutlich schlechter** (F1 U 0,38): Das stützt die Kritik, dass 14 U-Tags
  Umgebungsfragen nur grob erfassen.
- **Alle drei Messwege zeigen dieselbe Richtung:** Umgebungsfragen gehen weniger stark zurück als
  Grundlagenfragen. Die Größe des Unterschieds hängt vom Messweg ab (+9,7 bis +15,7 Pp.).
- **Korrektur nach Forman nicht bestimmt:** Ohne eine einzige erkannte S-Testfrage ist die Korrektur
  rechnerisch nicht möglich. Deshalb werden für D35 nur rohe Anteile berichtet (Nachtrag in D35).
- Mit einem menschlichen Goldstandard (Maßnahme 6) ließe sich prüfen, welche Referenz näher an
  menschlichen Urteilen liegt. Ohne ihn bleibt das offen.

## 4 Wie lösen andere Arbeiten ähnliche Klassifikationsprobleme? (Feedback 4)

| Arbeit | Was wird klassifiziert | Wie | Validierung | Bezug zu uns |
|---|---|---|---|---|
| Treude, Barzilay & Storey (2011) ○ | Fragetypen (how-to, Fehler, Konzept …) | Handkodierung | qualitativ | klassische Typologie, Ausgangspunkt der Kategorien |
| Allamanis & Sutton (2013) ✔ MSR | Thema, Fragetyp, Code | Topic-Modelle (LDA-Varianten) | – | Themen + Typ getrennt, wie TF3 vs. TF2 |
| Barua, Thomas & Hassan (2014) ○ EMSE | Themen und Trends | LDA über Titel und Text | manuelle Benennung | Vorbild Themenverlauf (TF3) |
| Beyer, Macho, Di Penta & Pinzger (2018 ICPC; 2020 EMSE) ✔ | 7 Fragekategorien (API usage, Conceptual, Discrepancy, Errors …) | Regex-Regeln vs. Random Forest auf Text | unabhängige Testmenge; Regex Precision/Recall ≈ 0,90, RF ≈ 0,88/0,87 | **nächste Parallele**: inhaltliche Kategorie je Frage aus dem Text, mit gelabelter Testmenge |
| Xu et al. (2021) Post2Vec, IEEE TSE ✔ | Repräsentation von Posts | Titel, Beschreibung, Code getrennt eingebettet, **Tags als Trainingssignal** | Tag-Empfehlung F1@5 | Tags + Text gemeinsam nutzen |
| He et al. (2022) PTM4Tag, ICPC ✔ (arXiv 2203.10965) | Tags | vortrainierte Modelle (CodeBERT u. a.) auf Titel/Text/Code | F1@k | trainierte Transformer schlagen ältere Verfahren |
| „Skill over Scale“ (arXiv 2306.03268) ✔ | Qualität, Schließung u. a. auf SO | kleine BERT-Modelle vs. GPT-4 | Testmengen | **feinabgestimmte kleine Modelle schlagen GPT-4** → trainieren statt nur prompten |
| Burtch, Lee & Chen (2024) ✔ Sci. Rep. | Themen über Tags (Top 50) | Tag = Thema, DiD gegen Vorjahr; Reddit als Kontrolle | – | Tag-Gruppen als Messung (unser Hauptweg bisher) |
| del Rio-Chanona et al. (2024) ✔ PNAS Nexus | Sprachen über 69 Tags | Tag-Zuordnung zu GitHub-Sprachen; DiD | – | dito |
| Han et al. (2026) ✔ arXiv 2609.36069 | Schwierigkeit (Basic/Intermediate/Advanced) | **lokales LLM (Qwen3-30B) als Annotator** nach Rubrik; BERTopic; Tags | **324 Fragen von 4 Personen, 124 als Goldstandard** | **fast unser Aufbau** – mit menschlichem Goldstandard |
| Kim, Vitale, Hemphill & Yu (2026) ✔ arXiv 2609.38563 | Nutzerrollen; „schwere“ Fragen | Regeln; XGBoost auf CodeT5-Einbettungen, trainiert auf LeetCode | im gelesenen Text keine Gütewerte | Beispiel für trainierten Klassifikator; fehlende Validierung als Negativbeispiel |
| Gilardi, Alizadeh & Kubli (2023) ✔ PNAS | Textannotation allgemein | ChatGPT zero-shot vs. MTurk | gegen geschulte Annotator:innen | LLM als Kodierer begründet |
| Ziems et al. (2024) ✔ Comput. Linguistics | 24–25 CSS-Aufgaben | 13 LLMs zero-shot | gegen Gold | LLMs < feinabgestimmte Modelle, aber brauchbare Übereinstimmung |
| Pangakis, Wolken & Fasching (2023) ✔ arXiv 2306.00176 | 27 Annotationsaufgaben | GPT-4 | gegen menschliche Labels | **Validierung je Aufgabe nötig** |
| Törnberg (2024) ✔ Sociologica 18(2) | Leitfaden | – | – | offene Modelle, Prompt-Stabilität, Validierung |
| Tunstall et al. (2022) ✔ arXiv 2209.11055 | – | SetFit (Few-Shot ohne Prompts) | Benchmarks | Begründung des Klassifikators |
| Forman (2008) ✔ DMKD 17(2) | Anteile aus Klassifikation | Adjusted Classify & Count | – | Korrektur der Textanteile |

**Muster:** Inhaltliche Kategorien je Frage werden in der Literatur **aus dem Text** (oft + Code)
bestimmt und **immer an einer menschlich gelabelten Testmenge** geprüft; Tags dienen als Themen oder
als Trainingssignal. Neuere Arbeiten nutzen LLMs als Annotator und trainieren darauf ein kleineres
Modell oder prüfen das LLM an einem Goldstandard. Unser Vorgehen passt dazu – bis auf den fehlenden
menschlichen Goldstandard und die fehlende Kombination von Text und Tags.

---

## 5 Quelle je Entscheidung (Feedback „zu jeder Entscheidung eine Quelle“)

„keine“ heißt: Es ist eine praktische oder datengetriebene Festlegung; dann im Paper die Begründung
nennen und – wo vorhanden – die Gegenprobe zeigen, statt eine Quelle zu erfinden.

| D | Entscheidung (kurz) | Quelle / Begründungsart |
|---|---|---|
| D01 | Antworten nur im 7-Tage-Fenster | keine; Datenlage (Oktober 2026 nur ~7 Tage beobachtbar); Fenster-Logik wie in Antwortzeit-Studien üblich |
| D02/D03 | neue Fragetypen getrennt | Stack Overflow (2025, 2026) Meta/Blog ✔ (Exposé) |
| D04/D16 | unterbrochene Zeitreihe, Fortschreibung + segmentierte Regression | Bernal, Cummins & Gasparrini (2017) ○; Wagner et al. (2002) ○ |
| D05/D18 | blinde Kodieransicht | Krippendorff (2018) ○ Content Analysis; Pangakis et al. (2023) ✔ |
| D06 | gesperrte Testmenge, einmal je Kandidat | Hastie, Tibshirani & Friedman (2009) ○; Raschka (2018, arXiv 1811.12808) ○ |
| D07 | Fragen beider Gruppen zählen in beiden + Gegenprobe | keine; Gegenprobe „nur eine Gruppe“ zeigt gleiche Richtung |
| D08 | Placebo-Test 2019→2021 | Lopez Bernal, Cummins & Gasparrini (2018) ○ (Kontrollen/Falsifikation in ITS) |
| D09 | fester Seed | Törnberg (2024) ✔ (Reproduzierbarkeit) |
| D10 | nur lokale Modelle | Törnberg (2024) ✔ (offene Modelle); Spirling (2023) ○ Nature |
| D11/D12/D17 | Antwortende, Expert:innen-Schwelle, Konzentration | **entfällt größtenteils** (Leonardi gestrichen); Schwelle ≥ 3 ohne Quelle, nur Gegenproben 2/5 |
| D13 | Textlänge ohne Code | Helic & Santos (2026) ○ (Länge von Fragen/Code) |
| D14 | Zeit bis zur ersten Antwort | keine Literaturquelle; Kennzahl folgt aus der Forschungsfrage (Exposé, TF1) |
| D15 | Tag-Synonyme zusammenführen | Stack Overflow Tag-Synonym-System (API) ✔ |
| D19/D27/D28 | Themen: BERTopic/NMF, Benennung durch LLM, Prüfung mit Zufallstiteln | Grootendorst (2022) ○; Lee & Seung (1999) ○; Chang et al. (2009) ○ (Intrusion-Tests); Han et al. (2026) ✔ (BERTopic auf SO) |
| D20/D21 | SetFit, Eingabe Titel+Text+Code | Tunstall et al. (2022) ✔; Xu et al. (2021) ✔ (Titel/Text/Code getrennt) |
| D22/D24 | LLMs als Kodierinstanzen, Modellwahl | Gilardi et al. (2023) ✔; Ziems et al. (2024) ✔; Törnberg (2024) ✔; Han et al. (2026) ✔; `docs/modellwahl.md` |
| D23/D29/D30 | Validierung / keine menschliche Prüfung | Pangakis et al. (2023) ✔; Törnberg (2024) ✔ – **beide sprechen gegen D30**; offen ansprechen |
| D25/D26 | Kappa-Schwelle, zweite Runde endgültig | Landis & Koch (1977) ○; McHugh (2012) ○ |
| Permutationstest | 10.000 Zufallsgruppen | Good (2005) ○ bzw. Ernst (2004) ○ |
| Bootstrap-/Wilson-KI | Konfidenzintervalle | Efron & Tibshirani (1993) ○; Wilson (1927) ○; Brown, Cai & DasGupta (2001) ○ |
| Cohens h | Effektstärke Anteile | Cohen (1988) ○ |
| Effektgrößen statt p-Werte | große Fallzahlen | Lin, Lucas & Shmueli (2013) ○ |
| Korrektur der Textanteile | Adjusted Classify & Count | Forman (2008) ✔ |
| D31 | Datenprüfung je Jahr eine Frage | keine; Abweichung von „rein zufällig“ begründet (sonst fast nur 2010–2016) |
| D32/D33 | Darstellung, Reproduzierbarkeit | Törnberg (2024) ✔ (Versionen dokumentieren) |

Hinweis: Han et al. (2026) und Kim et al. (2026) sind Preprints vom September 2026; Autorenlisten
stimmen mit dem Exposé überein. Die Validierungszahlen von Han et al. stehen laut Text im Supplement,
das nicht gelesen wurde.

---

## 6 Was ich umsetzen würde (Reihenfolge nach Nutzen)

| # | Maßnahme | Aufwand | Ändert Ergebnisse? |
|---|---|---|---|
| 1 | Forschungsfrage/Leonardi in Plan, D11, Gliederung, Ergebnisse anpassen; AP14 auf A1 reduzieren | klein | nein |
| 2 | TF2-Darstellung: absolute Zahlen + Anteile statt Index (F08, F10, F13, F14, F23, T6, ergebnisse.md) | mittel | nein (nur Darstellung) |
| 3 | T0 „Datengrundlage je Oktober“ | klein | nein |
| 4 | Quellenmatrix in `entscheidungen.md` übernehmen (Spalte „Quelle“), ○-Quellen am Original prüfen | klein (Team: Prüfen) | nein |
| 5 | Klassifikation je Frage aus Text + Tags (D35): LLM-Labels neu, SetFit mit Tags, Auswahl nach Macro-F1 – **umgesetzt 30.11.2026**, Kriterium verfehlt → Gegenprobe | 1 Sitzung + 5–6 h Rechenzeit | nein (nur Gegenprobe, gleiche Richtung) |
| 6 | Menschlicher Goldstandard 100–150 Fragen (Autor:innen, blind) | ≈ 1,5 h je Person | Gütewerte werden erstmals gegen Menschen gemessen |

Quellen (in dieser Sitzung geprüft): Burtch et al. 2024 (PMC11074245); del Rio-Chanona et al. 2024
(doi:10.1093/pnasnexus/pgae400); Han et al. 2026 (arXiv 2609.36069); Kim et al. 2026 (arXiv
2609.38563); Beyer et al. 2018/2020 (ICPC 2018, EMSE 25(3)); Allamanis & Sutton 2013 (MSR); Xu et al.
2021 (TSE, doi:10.1109/TSE.2021.3093761); He et al. 2022 (arXiv 2203.10965); arXiv 2306.03268;
Gilardi et al. 2023 (PNAS 120(30)); Ziems et al. 2024 (Comput. Linguist. 50(1)); Pangakis et al. 2023
(arXiv 2306.00176); Törnberg 2024 (Sociologica 18(2)); Tunstall et al. 2022 (arXiv 2209.11055);
Forman 2008 (DMKD 17(2)).
