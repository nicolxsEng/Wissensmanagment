# Kalibrierung Text + Tags (D35)

Erzeugt: 29.11.2026 18:41 · Prompt `fragen_tags` (2dfc55201c82) · 30 Kalibrierungsfragen (nicht in der Stichprobe)

- Cohens Kappa qwen ↔ phi: **0,63** [0,39; 0,90] (substanziell), Übereinstimmung 87% (n = 30)

| qwen \ phi | G | U | S |
|---|---|---|---|
| G | 23 | 1 | 0 |
| U | 0 | 3 | 0 |
| S | 0 | 3 | 0 |

Abweichungen:

- `F004` qwen: S (The question asks for a recommendation on which tool to use without describing a specific technical error or c) / phi: U (The solution depends on Power BI's capabilities and Power Automate's integration, which are environment-specif)
- `F061` qwen: S (The question asks how to resolve console errors without providing the specific error messages or code causing ) / phi: U (The cause of the problem likely depends on the specific environment setup, such as the version of IBM MobileFi)
- `F085` qwen: G (The problem lies in the code configuration; the user needs to know how to correctly reference a POM file conta) / phi: U (The solution depends on the correct configuration of Gradle and the specific setup of the Android project.)
- `F360` qwen: S (The question asks for architectural advice on how to implement a feature, not a solution to a concrete technic) / phi: U (The solution depends on the server environment and permissions, which are not specified.)
