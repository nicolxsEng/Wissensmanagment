# Was wir selbst machen müssen

*Stand 18.11.2026: Einordnen und Prüfen übernehmen lokale Sprachmodelle: zwei kodieren (Qwen, Phi-4), ein drittes prüft den Konsens (Ministral 3, D30). Wir ordnen nichts selbst ein (mit der Betreuerin abgesprochen). Übrig bleibt Durchsehen und Entscheiden.*

Abhaken mit `[x]`.

---

## 1 Leitfäden kurz durchsehen (optional, ca. 20 min)

- [ ] `docs/kodierleitfaden_tags.md` und `docs/kodierleitfaden_fragen.md` überfliegen: Passen Kategorien und Beispiele? Die Modelle bekommen genau diese Leitfäden als Anweisung.

## 2 Methodenteil: fehlende menschliche Prüfung

- [ ] Im Paper offen nennen, dass keine Person die Einordnungen geprüft hat (Textbausteine in `docs/ki_einsatz.md`) und dass dies mit der Betreuerin abgesprochen ist.

## 3 Ergebnisse durchsehen (beide, ca. 15 min)

- [ ] `docs/feedback_abgleich.md` lesen: Abgleich mit dem Feedback der Betreuerin, Bewertung jeder Entscheidung, Literatur zu Klassifikationsansätzen. Punkt 5 (Klassifikation je Frage aus Text **und** Tags) ist umgesetzt (D35, `results/classify_tags/bericht.md`, F24, T7b): Kriterium Macro-F1 0,70 knapp verfehlt (0,60, weil keine der 3 S-Testfragen erkannt), daher nach der vorab festgelegten Regel nur Gegenprobe; gleiche Richtung wie Tags und Text. Seit 01.12.2026 sind beide Text-Klassifikatoren auf alle 1.291.695 klassischen Fragen angewendet (D36, `results/classify_all/bericht.md`, T7c): Zahlen gezählt statt hochgerechnet, Ergebnis praktisch gleich. Offen: kleiner menschlicher Goldstandard (Punkt 6) – im Coaching klären.
- [ ] Quellen im Entscheidungsprotokoll (`docs/entscheidungen.md`, Spalte „Quelle“): mit ○ markierte am Original prüfen, bevor sie im Paper stehen.

- [ ] `results/ergebnisse.md` lesen: Kurzfassung aller Ergebnisse je Teilfrage mit Verweis auf Abbildungen (`figures/`) und Tabellen (`tables/tabellen.md`). Zahlen fürs Paper nur aus `results/kennzahlen.json`.

- [ ] `docs/ki_einsatz.md`: Tabelle „Ergebnisse der Prüfung“ ansehen (Prüfung durch Ministral bestanden: Tags κ 0,85, Fragen κ 0,82; `results/pruefung.md`)
- [ ] `results/checks.md`: automatischer Abgleich von 20 Fragen und 10 Antworten mit der API (alle Abweichungen erklärt)
- [ ] Literaturabgleich in `results/checks.md`: die Zahlen aus Burtch et al. (2024) und del Rio-Chanona et al. (2024) hat Claude Code aus den Originalen entnommen. Vor dem Zitieren im Paper kurz an den Originalen prüfen (ca. 10 min).

## 3b TF2 neu (D39, seit 03.12.2026)

- [x] **E1 mit der Betreuerin geklärt (03.12.2026):** Ihr ist es freigestellt; wir ordnen wegen des Aufwands (5 ECTS) **nicht** selbst ein. Ein viertes Modell prüft die Referenz (Variante B, D40). Im Paper als Grenze nennen: keine menschliche Prüfung, deshalb „Abweichung vom Modellpanel“ statt „Fehlerquote“.
- [ ] `docs/methode_tf2.md` lesen (ca. 20 min): wie die Tags festgelegt wurden, wie viele Fragen G/U/S sind, was ein Grenzfall ist, warum es nur ≈ 1 % Sonstige gibt und warum „10 % weglassen“ erst nach der neuen Runde geht.
- [ ] D39 in `docs/entscheidungen.md` lesen: Das sind die Regeln der neuen Runde, sie gelten vor jedem Lauf und werden danach nicht mehr geändert.
- [x] ~~Optional: das Mac-Modell `qwen3.5:9b` auf den PC kopieren~~ entfällt: AP19 lief am 03.12.2026 mit dem PC-Digest; alle neuen Labels stammen aus diesem einen Lauf.
- [ ] Vor Projektläufen auf dem PC den Projekt-Server starten (`scripts/ollama_projekt.ps1 start`, dann `$env:OLLAMA_HOST = "http://127.0.0.1:11435"`); der normale Ollama-Server bleibt unverändert.
- [ ] **Ergebnisse TF2 durchsehen (ca. 30 min):** `results/tf2_mixed/bericht.md` und `fehler.md`, Abbildungen F25–F30, Tabellen T11–T13, Abschnitt 5.1 in `docs/methode_tf2.md`. Kernaussage: 2022 → 2024 schrumpfen Umgebungsfragen um 14,7 Prozentpunkte [8,9; 20,4] weniger stark als Grundlagenfragen; Anteil Umgebung an G + U 30 % → 44 %; Placebo 2019 → 2021 flach. Beide Kriterien erfüllt, Text + Tags ist damit die Hauptmessung (D39 Regel 8).
- [ ] **Im Paper:** TF2 mit der Hauptmessung berichten (F25, T13), Tag-Weg, Text-Weg und D35 als Gegenproben (F26, F27). Textbausteine 3d, 3e, 4b und 5 in `docs/methode_tf2.md` Abschnitt 8.
- [ ] **Grenzen im Paper nennen:** keine menschliche Prüfung (Referenz = Mehrheit dreier Sprachmodelle, geprüft durch ein viertes); bei Grenzfällen weicht der Klassifikator in 37 % ab; das Placebo-Intervall ist eng, weil 2019 und 2021 denselben Korrekturterm haben; das Vorhersageintervall der Fortschreibung enthält die Unsicherheit der Korrektur nicht; nur Fragen mit Score ≥ 1 ergeben einen kleineren Unterschied (+9,9 Pp.).

## 4 Offene Entscheidungen

- [x] ~~Schwelle für „erkennbare Expert:innen“~~ entfällt (Leonardi-Teil gestrichen, D34)
- [ ] AP15 (KI-Erwähnungen im Fragetext) machen oder weglassen?
- [x] ~~D35 im Coaching zeigen: Soll die Messung aus Text + Tags trotz verfehltem Kriterium (nur wegen S, nur G/U 0,91) stärker gewichtet werden?~~ Erledigt durch D39 (03.12.2026): Text + Tags wird mit größeren Mengen neu gemessen; D35 bleibt unverändert als Gegenprobe.
- [ ] Format des Papers (Word, LaTeX, Typst). Tabellen liegen schon als LaTeX (Präambel: `booktabs, amssymb, array, adjustbox`), Markdown und CSV vor; Abbildungen als PDF und PNG.

## 7 Fürs Paper

- **Methodentext und Erklärung zum KI-Einsatz:** Textbausteine in `docs/ki_einsatz.md`
- **Modellwahl mit Literatur:** `docs/modellwahl.md`
- **Abweichungen vom Exposé:** `plan.md` Abschnitt 11 (269 statt 272 Tags, 24 statt 26 KI-Tags, neue Fragetypen ab 1.10.2025, sichtbare Antwortende, Kodierung durch Modelle)
