# AP17: Rechenumgebung und Wiedergabe (TF2, D39)

Erzeugt: 03.12.2026 00:07 von `scripts/21_tf2_umgebung.py`. Nur Fragen außerhalb der gesperrten Testmenge; nur Summen.

## Akzeptanz

- ☑ 0 ungültige Antworten
- ☑ Phi-4 ≥ 29/30 gleich wie Mac
- ☑ Ministral ≥ 29/30 gleich wie Mac
- ☑ zweimaliges Training ergibt identische Vorhersagen

## Rechner und Server

- Windows 11, GPU NVIDIA GeForce RTX 5070 Ti (16303 MiB), Treiber 621.40; PyTorch 2.15.0+cu132 (CUDA 13.2), Gerät `cuda`; Python 3.12.16.
- Ollama 0.40.19 über `http://127.0.0.1:11435` (Projekt-Server). Ollama-Standard; scripts/ollama_projekt.ps1 entfernt OLLAMA_FLASH_ATTENTION, OLLAMA_KV_CACHE_TYPE (u. a.) nur für den Projekt-Server.
- Variablen der Benutzerumgebung (gelten nur für den Hauptserver): `OLLAMA_FLASH_ATTENTION=1`, `OLLAMA_KV_CACHE_TYPE=q8_0`.
- Pakete: torch 2.15.0+cu132, setfit 1.2.0, sentence-transformers 6.3.0, transformers 5.23.0, scikit-learn 1.9.1, polars 2.1.0.

| Modell | Digest PC | Digest Mac | gleich |
|---|---|---|---|
| Qwen3.5-9B | `56671c2ab938` | `d63f830f28d5` | **nein** |
| Phi-4 14B | `ac896e5b8b34` | `ac896e5b8b34` | ja |
| Ministral 3 14B | `4760c35aeb9d` | `4760c35aeb9d` | ja |

## Wiedergabe der Labels (PC gegen Mac)

Prompt `fragen_tags` (Hash `2dfc55201c82`), Temperatur 0, Seed 20261116, Eingabe wie D35 (Titel, Tags, Text, Code-Auszug; kein Jahr, kein Score).

| Modell | Fragen | gleich wie Mac | ungültig | Abweichungen (Mac→PC) | s je Frage |
|---|---|---|---|---|---|
| Qwen3.5-9B | 30 Kalibrierungsfragen | 26/30 | 0 | G→S 1, G→U 1, S→U 2 | 0,56 |
| Phi-4 14B | 30 Kalibrierungsfragen | 30/30 | 0 | – | 0,65 |
| Ministral 3 14B | 30 zufällige Fragen des Trainingsteils | 30/30 | 0 | – | 0,98 |

- Mac-Läufe: `results/llm/kal-fragen-tags_{qwen,phi}.jsonl`, `results/llm/pruef-fragen-tags_ministral.jsonl`; PC-Antworten: `results/tf2_mixed/wiedergabe_*.jsonl`.
- Qwen läuft auf dem PC mit einem anderen Digest als auf dem Mac; das Ergebnis wird deshalb nur berichtet (kein Kriterium).
- „Gleich wie Mac“ heißt: dieselbe Einordnung wie im früheren Lauf desselben Modells, nicht „richtig“.
- Laufzeit AP19 hochgerechnet (4.250 Fragen × 3 Modelle, Median je Frage): ≈ 2,6 h.

## Wiederholbares Training

SetFit `sentence-transformers/all-mpnet-base-v2` (Rev. `12e86a3`, nicht die festgelegte `e8c3b32`, die auf dem PC nicht vorliegt), 128 Konsensfragen des Trainingsteils (D35-Labels, Auswahl Seed 20261133), 5 Iterationen, Seed 20261116, Gerät `cuda`; zwei Läufe in getrennten Prozessen mit `sov.device.make_deterministic`; Vorhersage auf allen 450 Fragen des Trainingsteils.

- Labels gleich: 450/450; größte Abweichung der Wahrscheinlichkeiten: 0; bitgleich: ja.
- Laufzeit je Lauf: 39,6, 33,8 s.
- Warnungen zu nicht deterministischen Operationen: keine.

## Nicht geprüft

- Wiedergabe nur an 30 Fragen je Modell; der volle Vergleich (450 alte Trainingsfragen) folgt in AP19.
- Ob ein Mac-Lauf mit dem neuen Qwen-Digest dieselben Labels gäbe (der PC-Digest ist auf dem Mac nicht vorhanden).
- Training mit der festgelegten Fassung des Basismodells: Sie liegt auf dem PC nicht vor und muss vor AP20 einmal von Hugging Face geladen werden (oder die Festlegung wird begründet geändert).
