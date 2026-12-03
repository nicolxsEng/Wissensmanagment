# Übergabe TF3: Themen mit Titel + Text auf dem PC (Stand 03.12.2026, 22 Uhr)

Für die Arbeit am Windows-PC (RTX 5070 Ti, 16 GB Grafikspeicher, 32 GB RAM). Das Dokument ist so
geschrieben, dass auch eine neue Claude-Sitzung auf dem PC damit allein weiterarbeiten kann.

## 1. Kurzfassung

- **TF3:** „Welche Themen prägen die Fragen, und wie oft ist KI selbst das Thema?“ Die Professorin
  will auf jeden Fall eine Themenanalyse. Es werden immer **alle** Fragen ausgewertet, nie eine
  Stichprobe.
- **D37** (BERTopic mit Qwen3-Embedding, nur Titel, alle 1.291.695 klassischen Fragen 2015–2026)
  lief vom 01.12., 23:07 Uhr, bis zum 03.12., 22 Uhr, auf dem Mac und wurde dann **gestoppt**. Die
  Themen gibt es, aber nach dem vorab festgelegten Kriterium (≥ 8 von 10 Prüftiteln passen)
  bestehen nur **17 %** der Themen.
- **Plan:** eine neue Runde **D43 mit Titel + Anfang des Fließtexts** auf dem PC. Vorher muss D43 in
  `docs/entscheidungen.md` festgelegt werden. D38 (Rechengerät) und D39–D42 (TF2) sind schon
  vergeben; vor dem Eintragen die nächste freie Nummer prüfen. Die D37-Ergebnisse bleiben gespeichert und werden
  mit berichtet.

## 2. Was D37 ergeben hat

Alle Dateien liegen im Repo, Einstellungen siehe D37 und `docs/plan_tf3.md`.

| Teil | Ergebnis |
|---|---|
| Vektoren | Qwen3-Embedding-0.6B (Rev. `97b0c61…`, fp16, Anweisung „Identify the topic or theme of the given Stack Overflow question title“) und all-MiniLM-L6-v2 für alle 1.291.695 Titel |
| Hauptmodell (haupt) | **431 Themen**, 31,2 % Ausreißer, `min_cluster_size` 646 (0,05 %), `min_samples` 10 |
| Benennen | Qwen3.5-9B, 431 Namen, 3 „unclear“ |
| **Prüfung haupt** | **75 von 431 Themen bestanden (17 %)**, 44 % der Prüftitel passen laut beiden Modellen. Qwen und Phi-4 stimmen bei 83 % überein (κ ≈ 0,65) |
| Prüfung zuordnung (Ausreißer zum nächsten Thema) | 42 von 431 (10 %), 36 % der Titel passen |
| Modell nur 2023–2026 (post) | 437 Themen, 27,5 % Ausreißer; **70 von 437 bestanden (16 %)**, 44 % passen |
| Stabilität, zweiter Seed | 428 Themen; ARI 0,90 auf Titeln, die in beiden Läufen einem Thema zugeordnet sind (0,53 inkl. Ausreißer) → **stabil** |
| Gegenprobe MiniLM | 327 Themen, 36,9 % Ausreißer; ARI 0,52 ohne Ausreißer (0,13 inkl.) → anderes Vektormodell, deutlich andere Themen |
| KI-Themen haupt | **0 von 431** Themen von beiden Modellen als KI eingestuft (uneinig: „Microsoft Bot Framework“, „Hugging Face model usage“) |
| KI-Themen post | **5 von 437**: LangChain, Hugging Face Modelle, LLM-API-Integration, Azure AI Search + OpenAI, GitHub Copilot. Zusammen 546 Titel = **0,67 %** der Fragen 2023–2026 (2023: 0,60 %, 2024: 0,72 %, 2025: 1,09 %, 2026: 1,13 %). Alle 5 bestehen die Namensprüfung nicht (0–5 von 10). |
| KI-Wortliste (`config/ai_mentions.txt`) | 1.439 Fragen mit Treffer in Titel, Text oder Code, 356 davon im Titel. Je Jahr 7–36 bis 2022, dann 709 (2023), 433 (2024), 153 (2025), 24 (2026). |
| **Nicht fertig** | FASTopic (Mac nach 165/200 Epochen abgebrochen, Speicher voll), Prüfung der KI-Treffer (nur 38 von 1.439, nur Qwen), `eval` mit Bericht, Abbildungen und Doku |

Zum Vergleich der alte Lauf **AP11** (MiniLM, Stichprobe von 882 Titeln je Jahr, 30 Themen): 1 von
30 Themen bestanden, ca. 26 % passende Titel.

### Warum die Prüfung schwach ausfällt (aus den Begründungen der Modelle)

1. **Die Namen sind zu eng.** Sie entstehen aus den 5 typischsten Titeln, zum Beispiel „Django
   request and form errors“. Ein Django-Titel zu Querysets passt dann laut Modell „nicht“.
2. **Manche Themen sind gemischt.** Am Rand der Cluster landen fremde Titel, zum Beispiel ein
   AmCharts-Titel im Django-Thema.
3. **Titel sind kurz** (≈ 8–12 Wörter). Das ist der Grund für D43: Der Fließtext soll die
   Cluster sauberer machen (Punkt 2). Gegen Punkt 1 hilft er nicht.

## 3. Vorschlag D43 (vor dem Start festlegen, nicht danach anpassen)

**Nur eine Sache ändern: die Eingabe der Vektoren.** Alles andere bleibt wie D37, sonst ist nicht
erkennbar, was geholfen hat.

| Punkt | Vorschlag | Bemerkung |
|---|---|---|
| Eingabe der Vektoren | Titel + „. “ + Fließtext (`body_text` aus `data/interim/texts.parquet`) **ohne** `[CODE]`-Platzhalter, auf 500 Zeichen gekürzt | Fließtext Median ≈ 600 Zeichen; Code bleibt draußen (Stacktraces würden die Themen zur Technik ziehen) |
| Längengrenze | `max_seq_length` = 256 Tokens | genügt für Titel + 500 Zeichen + Anweisung |
| Anweisung | „Identify the topic or theme of the given Stack Overflow question“ (statt „… question title“) | passt zur neuen Eingabe |
| Modelle, UMAP, HDBSCAN, Seed | unverändert wie D37 | |
| Schlüsselwörter (c-TF-IDF, KeyBERTInspired) | **weiter nur aus Titeln** | damit Benennen und Prüfen dieselbe Eingabe haben wie in D37 |
| Benennen und Prüfen | unverändert: Prompts `themen_namen` v1 und `themen_check` v1, 5 typische Titel, 10 Prüftitel, bestanden bei ≥ 8/10 | fairer Vergleich mit D37 |
| Prüftitel | **neu ziehen mit eigenem Seed** (z. B. `SEED + 100`) | sonst wäre die Prüfung zugleich Auswahlkriterium |
| Auswahlregel (vorab) | In die Abbildungen kommt der Lauf mit mehr bestandenen Themen im Hauptmodell; bei Gleichstand D37. **Beide werden berichtet.** | keine Auswahl nach Gefühl |
| Schritte | wie D37: haupt, zuordnung, post, KI-Themen, Seed 2, MiniLM, FASTopic, KI-Prüfung, eval | |
| KI-Wortliste und KI-Prüfung | unverändert; `ki_treffer.parquet` (1.439 Fragen) wiederverwenden. Die Prüfung nutzt schon Titel + Text + Code, hängt also nicht an D43. Auf dem PC **komplett neu** prüfen (eigener Ordner), die 38 Mac-Antworten nicht fortsetzen | anderes Gerät, evtl. andere Quantisierung |
| Ehrlichkeit | D28 sah „keine weitere Runde“ vor, D37 nannte sich „letzter Themenlauf“. D43 ist eine neue Runde nach bekanntem Ergebnis und muss so benannt werden | |

Offene Entscheidung, falls gewünscht: Eine zweite, getrennte Variante mit **breiteren Namen**
(z. B. Technologie statt Problem) würde Punkt 1 angehen. Das wäre ein neuer Namens-Prompt (v2) und
muss ebenfalls vorab festgelegt und getrennt berichtet werden.

## 4. Nötige Code-Änderungen (`scripts/20_topics_all.py`)

1. **Eigene Ordner für D43**, damit D37 nicht überschrieben wird. Heute sind `OUT_P`, `INT`, `RES`
   fest auf `…/topics_all`. Vorschlag: Umgebungsvariable `SOV_TOPICS_RUN=d43` → `…/topics_d43`,
   Themensätze in `coding/topics` mit Präfix `d43-` statt `alle-`, LLM-Antworten in eigenen
   Aufgabennamen (z. B. `themen-check-d43-haupt`).
2. **Eingabetext:** neue Funktion neben `titles_all()`, die `body_text` aus `texts.parquet` dazunimmt
   (über `load_texts`, Semi-Join auf `question_id`, gleiche Sortierung), `[CODE]` entfernt, kürzt.
   Für Schlüsselwörter, Benennen und Prüfen weiter `title` verwenden.
3. **Gerät:** schon erledigt (D38): `st_model()` und FASTopic nutzen `sov.device.torch_device()`,
   also `cuda` vor `mps` vor CPU. Noch zu tun: `max_seq_length` = 256 setzen und `batch` an die
   Karte anpassen (Durchsatz im Machbarkeitstest messen).
4. **Prüftitel-Seed** als eigener Parameter in `sheets()`.
5. Tests ergänzen (Eingabetext: `[CODE]` entfernt, Kürzung, Reihenfolge = `question_id`) und
   `ruff` sowie `pytest` grün halten.

## 5. Einrichtung auf dem PC (Windows)

- **Repo:** per Git holen (`git pull`). Die D37-Zwischenergebnisse und diese Übergabe sind auf
  `main` gepusht. Die PC-Einrichtung aus TF2 (AP17, D38–D42) liegt ebenfalls schon im Repo.
- **Daten** (nicht im Repo, vom Mac kopieren): `data/interim/questions.parquet` (107 MB),
  `data/interim/texts.parquet` (906 MB), `data/interim/topics_all/titel.parquet`,
  `data/processed/topics_all/ki_treffer.parquet`. Die Vektoren von D37 (`emb_qwen.npy`, 2,6 GB)
  nur, wenn FASTopic für D37 nachgeholt werden soll (siehe `docs/anleitung_fastopic_pc.md`).
- **Python-Umgebung:** `uv sync --group topics` genügt. Unter Windows kommt PyTorch laut D38
  automatisch aus dem CUDA-13.2-Index (`pyproject.toml`, `[tool.uv.sources]`); `uv run` ist
  also in Ordnung. Prüfen:
  `uv run python -c "import torch; print(torch.cuda.is_available())"` muss `True` zeigen.
  `PYTHONUTF8=1` setzen.
- **Ollama:** Für Projektläufe den eigenen Projekt-Server mit Standardeinstellungen benutzen
  (`scripts/ollama_projekt.ps1 start`, dann `$env:OLLAMA_HOST = "http://127.0.0.1:11435"`).
  Grund: Mit den PC-Einstellungen `OLLAMA_FLASH_ATTENTION=1` und `OLLAMA_KV_CACHE_TYPE=q8_0`
  stürzt `phi4:14b` beim Laden ab. Wie gut PC und Mac dieselben Labels liefern, hat TF2 in AP17
  geprüft (`results/tf2_mixed/umgebung.md`):

  | Modell | ID Mac | ID PC | gleiche Labels PC wie Mac |
  |---|---|---|---|
  | qwen3.5:9b | `d63f830f28d5` (nvfp4, MLX) | `56671c2ab938` | **26/30** (andere Fassung) |
  | phi4:14b | `ac896e5b8b34` | `ac896e5b8b34` | 30/30 |
  | ministral-3:14b | `4760c35aeb9d` | `4760c35aeb9d` | 30/30 |

  **Qwen ist auf dem PC also eine andere Fassung.** Das wird in D43 dokumentiert. Ein Vergleich
  D37 (Mac) gegen D43 (PC) vermischt sonst Eingabe und Modellfassung. Sauberer Ausweg: Die
  D37-Prüfung von haupt auf dem PC mit denselben Prüftiteln wiederholen (≈ 1 h). Dann sind beide
  Läufe mit derselben Modellfassung geprüft.
- **Rohdaten** in `../Datentest` werden nur gelesen, nie verändert.

## 6. Zeiten (gemessen auf dem Mac M4, 24 GB) und Schätzung für den PC

| Schritt | Mac (gemessen) | PC (geschätzt, im Machbarkeitstest messen) |
|---|---|---|
| Vektoren Qwen, nur Titel | 6,6 h (53 Titel/s) | – |
| Vektoren Qwen, Titel + 500 Zeichen | (Tage) | 2,5–4 h |
| UMAP + HDBSCAN, 1,29 Mio. | 27 min (MiniLM 19 min, post 2 min) | ähnlich, je nach CPU |
| Benennen, ≈ 430 Themen | 20 min | < 10 min |
| Prüfen, ≈ 4.300 Titel je Modell | Qwen 1,9–2,3 s, Phi-4 4,4–4,6 s je Titel → ≈ 8 h je Themensatz | ≈ 1,5 h je Themensatz (AP17 maß auf dem PC 0,56 s Qwen, 0,65 s Phi-4, 0,98 s Ministral je ganzer Frage) |
| KI-Themen, ≈ 870 Themen | 1,7 h | ≈ 20–30 min |
| FASTopic, 200 Epochen | 3 min je Epoche, später 14 min wegen Speichermangel (17,6 GB) | unklar; 16 GB Grafikspeicher könnten knapp werden |
| KI-Prüfung, 1.439 Fragen | ≈ 3,5 h (geschätzt) | ≈ 1 h |

Gesamt auf dem PC grob **8–12 h** für alle Schritte. Zuerst einen kurzen Machbarkeitstest machen:
nur Laufzeit und Speicher, keine Themen ansehen.

## 7. Projektregeln (gelten weiter)

- Nur **lokale Modelle** (Ollama, Hugging Face lokal), keine Cloud-LLM-APIs.
- Jede Entscheidung **vor** dem Lauf in `docs/entscheidungen.md` mit Quelle. Vorab festgelegte
  Regeln nicht nachträglich ändern, Abweichungen dokumentieren.
- `docs/ki_einsatz.md` nie kürzen, keine Einträge löschen, neue Zeilen für D37/D43 ergänzen. Das
  steht für D37 noch aus.
- Holdout-Sperren `results/classify/testlaeufe.json` und `results/classify_tags/testlaeufe.json`
  nie löschen oder ändern.
- Keine Nutzer-IDs in Ausgaben, API-Schlüssel nie ausgeben, keine kausalen Aussagen.
- Modellurteile nie als menschliche Urteile darstellen (D30).
- Commits nur auf Nachfrage, auf `main`, mit
  `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>` am Ende.

## 8. Danach (für D37 und D43 gemeinsam)

- `eval` laufen lassen (`results/topics_all*/bericht.md`, `zusammenfassung.json`).
- Abbildungen F19, F20, F22 und Erweiterung F18, Tabelle T8 und KI-Tabelle.
- `kennzahlen.json`, `ergebnisse.md`, `UEBERBLICK.md`, `plan.md`, `docs/ki_einsatz.md`, D37/D43 mit
  Ergebnis.
- Im Text offen: Die Themen sind ein beschreibender Überblick mit begrenzter Güte. Was davon
  belastbar ist, entscheiden die Gegenproben. Der Anteil von KI als Thema ist sehr klein
  (≈ 0,7 % der Fragen 2023–2026 in KI-Themen; 1.439 von 1,29 Mio. Fragen mit KI-Begriff).
