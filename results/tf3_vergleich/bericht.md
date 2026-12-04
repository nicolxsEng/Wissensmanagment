# TF3 Modellvergleich (AP25, D43 Teil A)

Erzeugt 04.12.2026 17:48. Stichprobe: 100.000 zufällige klassische Fragen 2015–2026; dieselben 400 Prüffragen für alle Kandidaten; je Kandidat 30 zufällige Themen mit 10 Prüffragen. Prüfung: Qwen3.5-9B und Phi-4 unabhängig, Prompt `themen_check_v2`. **Modellurteile, keine menschliche Prüfung.**

„Richtig eingeordnet“ = Frage hat ein Thema, und beide Modelle sagen, dass sie zum Namen passt. Fragen ohne Thema zählen als nicht richtig eingeordnet. Trennschärfe = Anteil der Fragen mit Thema, bei denen Phi-4 unter dem eigenen und den 4 ähnlichsten Themen das eigene wählt (Prompt `themen_wahl`).

| Kandidat | Vektoren | Verfahren | Namen | Themen | ohne Thema | richtig eingeordnet [95 %-KI] | Passung mit Thema | Trennschärfe (Wahl aus 5) | Prüfthemen bestanden | eindeutige Namen | κ Qwen/Phi | unclear |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| K1 | qwen_titel | bertopic | v1 | 426 | 27,3 % | 50,3 % [45,4 %; 55,1 %] | 65,0 % | 71,2 % | 13/30 | 99,8 % | 0,65 | 1 |
| K2 | qwen_titel | bertopic | v2 | 426 | 27,3 % | 62,3 % [57,4 %; 66,9 %] | 80,6 % | 74,4 % | 18/30 | 98,6 % | 0,59 | 2 |
| K3 | qwen_text | bertopic | v1 | 420 | 25,4 % | 50,8 % [45,9 %; 55,6 %] | 66,3 % | 73,9 % | 13/30 | 99,5 % | 0,62 | 0 |
| K4 | qwen_text | bertopic | v2 | 420 | 25,4 % | 62,3 % [57,4 %; 66,9 %] | 81,4 % | 77,1 % | 14/30 | 96,9 % | 0,60 | 1 |
| K5 | gte_text | bertopic | v2 | 221 | 50,4 % | 34,8 % [30,2 %; 39,5 %] | 68,5 % | 75,4 % | 20/30 | 99,5 % | 0,73 | 1 |
| K6 | minilm_text | bertopic | v2 | 231 | 44,5 % | 35,8 % [31,2 %; 40,6 %] | 65,3 % | 78,5 % | 12/30 | 99,6 % | 0,58 | 1 |
| K7 | qwen_text | fastopic | v2 | 157 | 0,0 % | 64,3 % [59,4 %; 68,8 %] | 64,3 % | 61,0 % | 11/30 | 97,5 % | 0,65 | 2 |
| K8 **(Sieger)** | qwen_text | zuordnung | v2 | 420 | 0,0 % | 75,3 % [70,8 %; 79,2 %] | 75,3 % | 74,5 % | 14/30 | 96,9 % | 0,64 | 1 |

Auswahlregel (D43): wählbar nur mit Trennschärfe höchstens 10 Prozentpunkte unter der besten; dann höchster Anteil richtig eingeordneter Prüffragen; Abstand < 3 Prozentpunkte → mehr bestandene Prüfthemen → kleinere Nummer (D43).
**Sieger: K8.**

## Zusatzprüfung nur am Titel (Nachtrag D43, nur berichtet)

Dieselben Prüffragen, alter Prompt `themen_check` v1, die Modelle sehen nur Namen und Titel (wie D37). Trennt den Effekt der Prüfung mit Textanfang vom Effekt des Verfahrens.

| Kandidat | richtig eingeordnet [95 %-KI] | Passung mit Thema | Qwen | Phi-4 | Prüfthemen bestanden |
|---|---|---|---|---|---|
| K1 | 35,8 % [31,2 %; 40,6 %] | 46,3 % | 63,1 % | 52,1 % | 9/30 |
| K8 | 59,5 % [54,6 %; 64,2 %] | 59,5 % | 74,8 % | 61,3 % | 3/30 |
