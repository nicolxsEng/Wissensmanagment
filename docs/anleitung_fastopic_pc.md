# FASTopic-Gegenprobe von D37 auf dem Windows-PC (optional)

Stand 03.12.2026. Nur nötig, wenn die FASTopic-Gegenprobe für **D37** nachgeholt werden soll. Für
die neue Runde mit Titel + Text siehe `docs/uebergabe_tf3_pc.md`.

Hintergrund: Auf dem Mac (M4, 24 GB) wurde FASTopic nach 165 von 200 Epochen abgebrochen, weil der
Speicher voll war (17,6 GB fest belegt, 13 GB ausgelagert, zuletzt 14 min je Epoche). Die
Einstellungen bleiben gleich (D37: dieselben Qwen-Vektoren, 431 Themen, 200 Epochen, Stapel
20.000, Vokabular 10.000, Seed 20261116). Das Gerät wählt das Skript seit D38 selbst (`cuda` vor
`mps` vor CPU). Ollama wird dafür **nicht** gebraucht.

## 1. Dateien

Repo per `git pull`. Zusätzlich vom Mac kopieren (nicht im Repo), Ordnerstruktur gleich lassen:

| Datei | Größe |
|---|---|
| `data/interim/topics_all/emb_qwen.npy` | 2,6 GB |
| `data/interim/topics_all/titel.parquet` | 33 MB |

`results/topics_all/modell_haupt.json` (Themenzahl 431) ist im Repo.

## 2. Umgebung (PowerShell, im Projektordner)

```powershell
uv sync --group topics
```

```powershell
uv run python -c "import torch; print(torch.cuda.is_available(), torch.cuda.get_device_name(0))"
```

Muss `True` und den Kartennamen zeigen (PyTorch kommt laut D38 unter Windows aus dem CUDA-Index).

## 3. Starten

```powershell
$env:PYTHONUTF8 = "1"; uv run --group topics python scripts\20_topics_all.py fastopic
```

- Erst wird das Vokabular gebaut (einige Minuten), dann zeigt ein Balken die Epochen `x/200`.
- Nach 2–3 Epochen die Zeit je Epoche ansehen; erwartet grob 20–40 s, also 1–2 h insgesamt.
- Grafikspeicher beobachten: `nvidia-smi -l 5` (16 GB auf der Karte).
- Bei `CUDA out of memory` oder mehreren Minuten je Epoche: abbrechen (Strg+C). Einstellungen
  nicht selbst ändern; jede Änderung gehört vorher in `docs/entscheidungen.md`.
- Fertig bei der Zeile `fastopic: 431 Themen in … min`.

## 4. Danach

Es entstehen `data/processed/topics_all/labels_fastopic.parquet`,
`data/interim/topics_all/themen_fastopic.json` und `results/topics_all/modell_fastopic.json`
(mit Gerät, Paketversionen und Laufzeit). Dann `scripts/20_topics_all.py eval` für den Bericht.
Der Wechsel der Hardware wird in D37 nachgetragen; wegen anderer Hardware weichen die Ergebnisse
minimal von einem Mac-Lauf ab, für eine Gegenprobe ist das unproblematisch.
