# Kodierung Text + Tags (D35)

Erzeugt: 30.11.2026 00:06 · Prompt `fragen_tags` (2dfc55201c82) · 600 Stichprobenfragen

## Übereinstimmung der Kodiermodelle

- Cohens Kappa qwen ↔ phi: **0,59** [0,52; 0,65] (mittelmäßig), Übereinstimmung 80% (n = 600)

| qwen \ phi | G | U | S |
|---|---|---|---|
| G | 323 | 57 | 7 |
| U | 40 | 138 | 0 |
| S | 11 | 8 | 16 |

Konsens: 477 Fragen (G 323, S 16, U 138); davon Test 123.

## Prüfung durch die dritte Modellfamilie (D29/D30, gleiche 100 Prüffragen)

- κ ministral-3:14b ↔ Konsens: **0,90** [0,81; 0,98], 95% (n = 88) → **bestätigt**

## Vergleich mit der Referenz ohne Tags (Fragen, die in beiden Konsens sind)

| ohne Tags \ mit Tags | G | U | S |
|---|---|---|---|
| G | 264 | 2 | 0 |
| U | 5 | 126 | 0 |
| S | 1 | 0 | 14 |
