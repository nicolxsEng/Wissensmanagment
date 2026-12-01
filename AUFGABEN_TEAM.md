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

## 4 Offene Entscheidungen

- [x] ~~Schwelle für „erkennbare Expert:innen“~~ entfällt (Leonardi-Teil gestrichen, D34)
- [ ] AP15 (KI-Erwähnungen im Fragetext) machen oder weglassen?
- [ ] D35 im Coaching zeigen: Soll die Messung aus Text + Tags trotz verfehltem Kriterium (nur wegen S, nur G/U 0,91) stärker gewichtet werden? Nach den vorab festgelegten Regeln bleibt sie Gegenprobe; jede Änderung müsste im Paper als nachträgliche Abweichung stehen.
- [ ] Format des Papers (Word, LaTeX, Typst). Tabellen liegen schon als LaTeX (Präambel: `booktabs, amssymb, array, adjustbox`), Markdown und CSV vor; Abbildungen als PDF und PNG.

## 7 Fürs Paper

- **Methodentext und Erklärung zum KI-Einsatz:** Textbausteine in `docs/ki_einsatz.md`
- **Modellwahl mit Literatur:** `docs/modellwahl.md`
- **Abweichungen vom Exposé:** `plan.md` Abschnitt 11 (269 statt 272 Tags, 24 statt 26 KI-Tags, neue Fragetypen ab 1.10.2025, sichtbare Antwortende, Kodierung durch Modelle)
