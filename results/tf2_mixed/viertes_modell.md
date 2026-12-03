# Viertes Modell: Auswahl und Lauffähigkeit (D40)

Erzeugt: 03.12.2026 08:08 · Prompt `fragen_tags` (2dfc55201c82, unverändert) · Projekt-Server http://127.0.0.1:11435

| Kriterium (docs/modellwahl.md) | Gemma 4 12B |
|---|---|
| K1 lokal, offene Gewichte | ja (Ollama, `gemma4:12b`) |
| K2 freie Lizenz | Apache 2.0 (laut `ollama show`) |
| K3 passt auf die Hardware | 8,0 GB (Q4_K_M) auf 16 GB GPU-Speicher |
| K4 aktuelle Generation | Gemma 4 (Google, 2026) |
| K5 Transparenz der Trainingsdaten | gering (wie Qwen, Phi-4, Ministral) |
| K6 anderer Entwickler | Google (Panel: Alibaba, Microsoft, Mistral AI) |
| K7 feste Version | Digest `6114515d63c1`, Temperatur 0, Seed 20261116 |

**Lauffähigkeit an den 30 Kalibrierungsfragen:** 0 ungültige Antworten, 2,5 s je Frage →**lauffähig**. Verteilung: G 22, U 6, S 2.

Die Kalibrierungsfragen gehören weder zum Pool noch zur Prüfmenge. Der Prompt wurde nicht verändert; die Übereinstimmung mit dem Panel wird erst auf der Prüfmenge gemessen.
