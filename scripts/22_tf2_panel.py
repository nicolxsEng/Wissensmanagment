"""AP19: Neue Stichprobe und Einordnung durch das Modell-Panel (D39), Prüfung durch ein viertes
Modell (D40).

Vorher den Projekt-Server starten (Ollama mit Standardeinstellungen, AP17):
    powershell -ExecutionPolicy Bypass -File scripts/ollama_projekt.ps1 start
    $env:OLLAMA_HOST = "http://127.0.0.1:11435"

uv run python scripts/22_tf2_panel.py stichprobe  # Pool 2.400 + 450 alt, Prüfmenge 1.400
uv run python scripts/22_tf2_panel.py viertes     # viertes Modell an 30 Kalibrierungsfragen
uv run python scripts/22_tf2_panel.py panel       # 3 Modelle × 4.250, viertes × 1.400 (≈ 3 h)
uv run python scripts/22_tf2_panel.py auswerten   # Mehrheit, Übereinstimmung, Kriterium (a)

Ausgaben: coding/questions/tf2/{stichprobe_intern.csv, llm_<modell>.csv, panel.csv},
data/interim/tf2_mixed/eingaben.parquet, results/llm/tf2-*.jsonl,
results/tf2_mixed/{viertes_modell.md, panel.md, panel.json}.
Die Einordnung sieht Titel, Tags, Text und Code-Auszug, kein Jahr und keinen Score (D39 Regel 2).
"""

import json
import sys
from collections import Counter
from datetime import datetime
from urllib.parse import urlparse

import polars as pl

from sov import config
from sov.agreement import crosstab, kappa_ci, landis_koch
from sov.classify.data import with_inputs_tags
from sov.coding import read_sheet
from sov.io import load_questions, load_texts
from sov.llm import load_prompt, model_digests, run_task
from sov.repro import compare_labels
from sov.tf2 import (
    anonymous_codes,
    draw_tf2_sample,
    fleiss_kappa,
    gwet_ac1,
    krippendorff_alpha,
    majority,
    vote_counts,
)

Q = config.CODING_DIR / "questions"
TF2 = Q / "tf2"
OUT = config.TF2_DIR
INTERIM = config.TF2_INTERIM
SAMPLE = TF2 / "stichprobe_intern.csv"
INPUTS = INTERIM / "eingaben.parquet"
PANEL_CSV = TF2 / "panel.csv"
OLD_CODED = config.PROCESSED_DIR / "classify_coded_inputs_tags.parquet"
CATS = list(config.QUESTION_CATEGORIES)
PANEL = list(config.TF2_PANEL)
VAL = config.TF2_VALIDATOR
YEARS = list(range(config.TREND_START, config.YEARS[-1] + 1))
TASK_PANEL, TASK_VAL, TASK_KAL = "tf2-panel", "tf2-viertes", "tf2-kal-viertes"


def de(x: float, d: int = 2) -> str:
    return f"{x:.{d}f}".replace(".", ",")


def pct(x: float, d: int = 1) -> str:
    return f"{100 * x:.{d}f} %".replace(".", ",")


def period(y: int) -> str:
    for a, b in config.TF2_PERIODS:
        if a <= y <= b:
            return f"{a}–{b}"
    raise ValueError(y)


def _check_setup(keys: list[str]) -> dict[str, str]:
    """Projekt-Server, Prompt-Hash und Digest des vierten Modells prüfen; Digests zurückgeben."""
    if urlparse(config.OLLAMA_URL).port != config.TF2_PROJECT_PORT:
        raise SystemExit(f"{config.OLLAMA_URL} ist nicht der Projekt-Server (Port "
                         f"{config.TF2_PROJECT_PORT}); erst scripts/ollama_projekt.ps1 start, "
                         "dann OLLAMA_HOST setzen.")  # fmt: skip
    _, phash = load_prompt(config.TF2_PROMPT)
    if phash != config.TF2_PROMPT_HASH:
        raise SystemExit(f"Prompt-Hash {phash} ≠ {config.TF2_PROMPT_HASH}: Prompt verändert (D39)")
    digests = model_digests()
    out = {}
    for k in keys:
        name = config.LLM_MODELS[k]
        if name not in digests:
            raise SystemExit(f"{name} fehlt auf {config.OLLAMA_URL}")
        out[k] = digests[name]
    if VAL in out and not out[VAL].startswith(config.TF2_VALIDATOR_DIGEST):
        raise SystemExit(f"Digest von {config.LLM_MODELS[VAL]} ≠ festgelegt (D40)")
    return out


# ----------------------------------------------------------------------------- stichprobe
def stichprobe() -> None:
    if SAMPLE.exists():
        raise SystemExit(f"{SAMPLE} gibt es schon; die Stichprobe wird nur einmal gezogen.")
    coded = pl.read_csv(Q / "stichprobe_intern.csv")  # 600 + 30 bisher kodierte Fragen
    split = pl.read_csv(Q / "split.csv")
    old = coded.join(split.select("code", pl.col("split").alias("s2")), on="code", how="left")
    old = old.filter((pl.col("set") == "stichprobe") & (pl.col("split") == "train"))
    assert (old["s2"] == "train").all() and old.height == 450, "alter Trainingsteil passt nicht"
    q = load_questions(["question_id", "year", "is_classic"])
    new = draw_tf2_sample(q, set(coded["question_id"].to_list()), YEARS)
    alt = old.select("question_id", "year", pl.lit("pool").alias("teil"),
                     pl.col("code").alias("alt_code"))  # fmt: skip
    cast = {"question_id": pl.Int64, "year": pl.Int64}
    allq = pl.concat([
        new.with_columns(herkunft=pl.lit("neu"), alt_code=pl.lit(None, pl.String)).cast(cast),
        alt.with_columns(herkunft=pl.lit("alt")).select("question_id", "year", "teil",
                                                        "herkunft", "alt_code").cast(cast),
    ]).sort("question_id")  # fmt: skip
    allq = allq.with_columns(code=pl.Series(anonymous_codes(allq.height, seed=config.SEED + 19)))
    ids = allq["question_id"].to_list()
    qt = load_questions(["question_id", "tags"]).filter(pl.col("question_id").is_in(ids))
    t = (load_texts(["question_id", "title", "body_text", "body_code"])
         .filter(pl.col("question_id").is_in(ids)).collect())  # fmt: skip
    inp = with_inputs_tags(t.join(qt, on="question_id"))
    assert inp.height == allq.height, "Texte fehlen"
    # Wiedergabe: Die 450 alten Fragen bekommen denselben Text wie in D35
    oldt = pl.read_parquet(OLD_CODED).select(pl.col("code").alias("alt_code"),
                                             pl.col("text").alias("alt_text"))  # fmt: skip
    chk = allq.join(inp.select("question_id", "text"), on="question_id").join(oldt, on="alt_code")
    assert chk.height == 450 and (chk["text"] == chk["alt_text"]).all(), "Text ≠ D35"
    TF2.mkdir(parents=True, exist_ok=True)
    INTERIM.mkdir(parents=True, exist_ok=True)
    allq.select("code", "question_id", "year", "teil", "herkunft", "alt_code").sort(
        "code").write_csv(SAMPLE)  # fmt: skip
    allq.join(inp.select("question_id", "text"), on="question_id").select(
        "code", "text").sort("code").write_parquet(INPUTS)  # fmt: skip
    n = allq.group_by("teil", "herkunft").len().sort("teil", "herkunft")
    print("Stichprobe gezogen:", ", ".join(f"{a}/{b} {c}" for a, b, c in n.rows()))


def _items(teil: str | None = None) -> list[tuple[str, str]]:
    s = pl.read_csv(SAMPLE)
    if teil:
        s = s.filter(pl.col("teil") == teil)
    df = pl.read_parquet(INPUTS).join(s.select("code"), on="code").sort("code")
    cut = config.LLM_INPUT_MAX_CHARS
    return [(c, t[:cut]) for c, t in df.select("code", "text").iter_rows()]


# ----------------------------------------------------------------------------- viertes Modell
def viertes() -> None:
    """D40: Lauffähigkeit an den 30 Kalibrierungsfragen, Prompt unverändert."""
    dig = _check_setup([VAL])
    kal = pl.read_parquet(OLD_CODED).filter(pl.col("set") == "kalibrierung").sort("code")
    items = [(c, t[: config.LLM_INPUT_MAX_CHARS]) for c, t in kal.select("code", "text").rows()]
    res = run_task(TASK_KAL, VAL, items, config.TF2_PROMPT, CATS, digest=dig[VAL])
    raw = (config.LLM_DIR / f"{TASK_KAL}_{VAL}.jsonl").read_text("utf-8").splitlines()
    lines = [json.loads(x) for x in raw]
    dauer = [r["dauer_s"] for r in lines if r["dauer_s"]]
    invalid = int(res["kategorie"].is_null().sum())
    dist = Counter(res["kategorie"].drop_nulls().to_list())
    ok = invalid == 0
    info = {
        "datum": datetime.now().isoformat(timespec="seconds"),
        "modell": config.LLM_MODELS[VAL], "digest": dig[VAL],
        "herkunft": "Ollama-Bibliothek registry.ollama.ai/library/gemma4:12b (Google)",
        "lizenz": "Apache 2.0", "parameter": "11,9 Mrd.", "quantisierung": "Q4_K_M",
        "fragen": len(items), "ungueltig": invalid,
        "sekunden_je_frage": round(sum(dauer) / len(dauer), 2) if dauer else None,
        "verteilung": dict(dist), "lauffaehig": ok,
    }  # fmt: skip
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "viertes_modell.json").write_text(json.dumps(info, indent=2, ensure_ascii=False) + "\n",
                                             encoding="utf-8")  # fmt: skip
    md = [
        "# Viertes Modell: Auswahl und Lauffähigkeit (D40)", "",
        f"Erzeugt: {datetime.now():%d.%m.%Y %H:%M} · Prompt `{config.TF2_PROMPT}` "
        f"({config.TF2_PROMPT_HASH}, unverändert) · Projekt-Server {config.OLLAMA_URL}", "",
        "| Kriterium (docs/modellwahl.md) | Gemma 4 12B |", "|---|---|",
        "| K1 lokal, offene Gewichte | ja (Ollama, `gemma4:12b`) |",
        "| K2 freie Lizenz | Apache 2.0 (laut `ollama show`) |",
        "| K3 passt auf die Hardware | 8,0 GB (Q4_K_M) auf 16 GB GPU-Speicher |",
        "| K4 aktuelle Generation | Gemma 4 (Google, 2026) |",
        "| K5 Transparenz der Trainingsdaten | gering (wie Qwen, Phi-4, Ministral) |",
        "| K6 anderer Entwickler | Google (Panel: Alibaba, Microsoft, Mistral AI) |",
        f"| K7 feste Version | Digest `{dig[VAL][:12]}`, Temperatur 0, Seed {config.SEED} |", "",
        f"**Lauffähigkeit an den 30 Kalibrierungsfragen:** {invalid} ungültige Antworten, "
        f"{de(info['sekunden_je_frage'] or 0, 1)} s je Frage → "
        f"**{'lauffähig' if ok else 'NICHT lauffähig'}**."
        " Verteilung: " + ", ".join(f"{k} {dist.get(k, 0)}" for k in CATS) + ".", "",
        "Die Kalibrierungsfragen gehören weder zum Pool noch zur Prüfmenge. Der Prompt wurde "
        "nicht verändert; die Übereinstimmung mit dem Panel wird erst auf der Prüfmenge gemessen.",
    ]  # fmt: skip
    (OUT / "viertes_modell.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))
    if not ok:
        raise SystemExit("Viertes Modell nicht lauffähig – nicht für die Prüfmenge verwenden.")


# ----------------------------------------------------------------------------- panel
def _write_sheet(key: str, df: pl.DataFrame) -> None:
    df.rename({"id": "code"}).write_csv(TF2 / f"llm_{key}.csv", separator=";", include_bom=True)


def panel() -> None:
    info = json.loads((OUT / "viertes_modell.json").read_text(encoding="utf-8"))
    if not info["lauffaehig"]:
        raise SystemExit("Viertes Modell nicht lauffähig (viertes_modell.json)")
    dig = _check_setup([*PANEL, VAL])
    items = _items()
    for k in PANEL:
        res = run_task(TASK_PANEL, k, items, config.TF2_PROMPT, CATS, digest=dig[k])
        _write_sheet(k, res)
        print(f"{k}: {res.height} Fragen, ungültig {res['kategorie'].is_null().sum()}", flush=True)
    res = run_task(TASK_VAL, VAL, _items("pruef"), config.TF2_PROMPT, CATS, digest=dig[VAL])
    _write_sheet(VAL, res)
    print(f"{VAL}: {res.height} Prüffragen, ungültig {res['kategorie'].is_null().sum()}")


# ----------------------------------------------------------------------------- auswerten
def build_panel() -> pl.DataFrame:
    s = pl.read_csv(SAMPLE)
    votes = {k: dict(read_sheet(TF2 / f"llm_{k}.csv").select("code", "kategorie").iter_rows())
             for k in PANEL}  # fmt: skip
    rows = []
    for code in s["code"].to_list():
        v = [votes[k].get(code) for k in PANEL]
        lab, sich = majority(v)
        c = vote_counts([v])[0]
        counts = {f"n_{x}": int(n) for x, n in zip(CATS, c, strict=True)}
        rows.append({"code": code, **dict(zip(PANEL, v, strict=True)), "label": lab,
                     "sicherheit": sich, **counts})  # fmt: skip
    df = pl.DataFrame(rows, schema_overrides={k: pl.String for k in [*PANEL, "label"]})
    return df.join(s.select("code", "teil", "herkunft"), on="code").sort("code")


def _agreement(df: pl.DataFrame) -> dict:
    m = vote_counts(df.select(PANEL).rows())
    return {"fleiss_kappa": fleiss_kappa(m), "krippendorff_alpha": krippendorff_alpha(m),
            "gwet_ac1": gwet_ac1(m), "n": df.height}  # fmt: skip


def _kappa(df: pl.DataFrame) -> dict | None:
    d = df.filter(pl.col("label").is_not_null() & pl.col(VAL).is_not_null())
    if d.height < 10:
        return None
    return kappa_ci(d[VAL].to_list(), d["label"].to_list(), CATS)


def auswerten() -> None:
    p = build_panel()
    p.write_csv(PANEL_CSV)
    s = pl.read_csv(SAMPLE).select("code", "year")
    p = p.join(s, on="code").with_columns(
        zeitraum=pl.col("year").map_elements(period, return_dtype=pl.String)
    )
    res = {"datum": datetime.now().isoformat(timespec="seconds"), "n": p.height}
    # ungültige Antworten je Modell
    res["ungueltig"] = {k: int(p[k].is_null().sum()) for k in PANEL}
    # Übereinstimmung im Panel (alle 4.250, je Zeitraum)
    res["panel"] = _agreement(p.filter(pl.all_horizontal(pl.col(PANEL).is_not_null())))
    res["panel_je_zeitraum"] = {
        z: _agreement(p.filter((pl.col("zeitraum") == z)
                               & pl.all_horizontal(pl.col(PANEL).is_not_null())))
        for z in sorted(p["zeitraum"].unique().to_list())}  # fmt: skip
    # Verteilung je Modell und Mehrheit; Sicherheit je Jahr
    res["verteilung"] = {
        k: {c: int((p[k] == c).sum()) for c in CATS} for k in [*PANEL, "label"]}  # fmt: skip
    res["sicherheit"] = {x: int((p["sicherheit"] == x).sum()) for x in ("3:0", "2:1", "keine")}
    sj = (p.group_by("year").agg(n=pl.len(), grenz=(pl.col("sicherheit") == "2:1").sum(),
                                 keine=(pl.col("sicherheit") == "keine").sum())
          .sort("year"))  # fmt: skip
    res["sicherheit_je_jahr"] = sj.to_dicts()
    res["mehrheit_je_zeitraum"] = {
        z: {c: int(((p["zeitraum"] == z) & (p["label"] == c)).sum()) for c in CATS}
        for z in sorted(p["zeitraum"].unique().to_list())}  # fmt: skip
    # PC gegen Mac auf den 450 alten Fragen (D35-Läufe auf dem Mac, gleicher Prompt)
    s_alt = pl.read_csv(SAMPLE).filter(pl.col("herkunft") == "alt").select("code", "alt_code")
    pcmac = {}
    for k in PANEL:
        mac = dict(read_sheet(Q / f"llm_fragen_tags_{k}.csv").select("code", "kategorie").rows())
        pc = dict(p.select("code", k).rows())
        ref = {alt: mac[alt] for _, alt in s_alt.rows() if mac.get(alt)}
        new = {alt: pc.get(code) for code, alt in s_alt.rows() if alt in ref}
        cmp = compare_labels(ref, new)
        pcmac[k] = {kk: cmp[kk] for kk in ("n", "gleich", "anteil_gleich", "ungueltig")}
    res["pc_mac_alt450"] = pcmac
    # Kriterium (a): viertes Modell gegen die Panel-Mehrheit auf der Prüfmenge (D40)
    vote4 = dict(read_sheet(TF2 / f"llm_{VAL}.csv").select("code", "kategorie").rows())
    pr = p.filter(pl.col("teil") == "pruef").with_columns(
        pl.col("code").replace_strict(vote4, default=None).alias(VAL)
    )
    res["pruef_n"] = pr.height
    res["pruef_ohne_mehrheit"] = int(pr["label"].is_null().sum())
    res["viertes_ungueltig"] = int(pr[VAL].is_null().sum())
    ka = _kappa(pr)
    res["kriterium_a"] = {**ka, "erfuellt": ka["kappa"] >= config.KAPPA_MIN}
    res["kappa_viertes_je_sicherheit"] = {
        x: _kappa(pr.filter(pl.col("sicherheit") == x)) for x in ("3:0", "2:1")
    }
    res["kappa_viertes_je_zeitraum"] = {
        z: _kappa(pr.filter(pl.col("zeitraum") == z))
        for z in sorted(pr["zeitraum"].unique().to_list())}  # fmt: skip
    d = pr.filter(pl.col("label").is_not_null() & pl.col(VAL).is_not_null())
    res["kreuztabelle_viertes"] = crosstab(d["label"].to_list(), d[VAL].to_list(), CATS,
                                           "panel", VAL).to_dicts()  # fmt: skip
    res["kappa_einzeln_gegen_viertes"] = {
        k: kappa_ci(*zip(*[(a, b) for a, b in pr.select(k, VAL).rows() if a and b],
                         strict=True), CATS)["kappa"] for k in PANEL}  # fmt: skip
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "panel.json").write_text(json.dumps(res, indent=2, ensure_ascii=False) + "\n",
                                    encoding="utf-8")  # fmt: skip
    _report(res)


def _report(r: dict) -> None:
    names = {k: config.LLM_MODELS[k] for k in [*PANEL, VAL]}
    ka = r["kriterium_a"]
    pn = r["panel"]
    lines = [
        "# Panel der neuen TF2-Runde (AP19, D39, D40)", "",
        f"Erzeugt: {datetime.now():%d.%m.%Y %H:%M} · Prompt `{config.TF2_PROMPT}` "
        f"({config.TF2_PROMPT_HASH}) · {r['n']} Fragen (Pool 2.850, Prüfmenge 1.400) · "
        "Projekt-Server auf dem PC (AP17). Alle Labels stammen von Sprachmodellen; keine Person "
        "hat sie geprüft (D30, D40).", "",
        "## Ungültige Antworten", "",
        ", ".join(f"{names[k]} {v} ({pct(v / r['n'], 2)})" for k, v in r["ungueltig"].items())
        + f"; viertes Modell {r['viertes_ungueltig']} von {r['pruef_n']}.", "",
        "## Übereinstimmung im Panel (nur berichtet, D39 Regel 7)", "",
        "| Menge | n | Fleiss-κ | Krippendorffs α | Gwets AC1 |", "|---|---|---|---|---|",
        f"| alle | {pn['n']} | {de(pn['fleiss_kappa'])} | {de(pn['krippendorff_alpha'])} | "
        f"{de(pn['gwet_ac1'])} |",
        *[f"| {z} | {a['n']} | {de(a['fleiss_kappa'])} | {de(a['krippendorff_alpha'])} | "
          f"{de(a['gwet_ac1'])} |" for z, a in r["panel_je_zeitraum"].items()], "",
        "## Verteilung je Modell und Mehrheit (alle Fragen)", "",
        "| | " + " | ".join(CATS) + " |", "|---|" + "---|" * len(CATS),
        *[f"| {names.get(k, 'Mehrheit')} | " + " | ".join(str(v[c]) for c in CATS) + " |"
          for k, v in r["verteilung"].items()], "",
        f"Sicherheit: einstimmig (`3:0`) {r['sicherheit']['3:0']}, Grenzfall (`2:1`) "
        f"{r['sicherheit']['2:1']}, ohne Mehrheit {r['sicherheit']['keine']}.", "",
        "| Jahr | Fragen | Grenzfälle | Anteil | ohne Mehrheit |", "|---|---|---|---|---|",
        *[f"| {x['year']} | {x['n']} | {x['grenz']} | {pct(x['grenz'] / x['n'])} | {x['keine']} |"
          for x in r["sicherheit_je_jahr"]], "",
        "## Wiedergabe: PC gegen Mac auf den 450 alten Trainingsfragen", "",
        *[f"- {names[k]}: {v['gleich']}/{v['n']} gleich ({pct(v['anteil_gleich'])})"
          for k, v in r["pc_mac_alt450"].items()], "",
        f"## Gültigkeit der Referenz: viertes Modell ({names[VAL]}) auf der Prüfmenge (D40)", "",
        f"- Prüffragen {r['pruef_n']}, davon ohne Panel-Mehrheit {r['pruef_ohne_mehrheit']}.",
        f"- **Kriterium (a): κ(viertes Modell, Panel-Mehrheit) = {de(ka['kappa'])} "
        f"[{de(ka['ci_low'])}; {de(ka['ci_high'])}]**, Übereinstimmung "
        f"{pct(ka['uebereinstimmung'])}, n = {ka['n']} ({landis_koch(ka['kappa'])}) → "
        f"**{'erfüllt' if ka['erfuellt'] else 'NICHT erfüllt'}** (Schwelle "
        f"{de(config.KAPPA_MIN)}).",
        *[f"- nur `{x}`: κ = {de(v['kappa'])} [{de(v['ci_low'])}; {de(v['ci_high'])}], "
          f"n = {v['n']}" for x, v in r["kappa_viertes_je_sicherheit"].items() if v],
        *[f"- {z}: κ = {de(v['kappa'])} [{de(v['ci_low'])}; {de(v['ci_high'])}], n = {v['n']}"
          for z, v in r["kappa_viertes_je_zeitraum"].items() if v],
        "- Zum Vergleich κ jedes Panel-Modells allein gegen das vierte Modell: "
        + ", ".join(f"{names[k]} {de(v)}" for k, v in r["kappa_einzeln_gegen_viertes"].items()),
        "", "| Panel \\ viertes Modell | " + " | ".join(CATS) + " |",
        "|---|" + "---|" * len(CATS),
        *[f"| {x['panel']} | " + " | ".join(str(x[c]) for c in CATS) + " |"
          for x in r["kreuztabelle_viertes"]], "",
        "Sprache (D39 Regel 11, D40): „Übereinstimmung mit einem unabhängigen Modell“, keine "
        "Fehlerquote.",
    ]  # fmt: skip
    (OUT / "panel.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    step = sys.argv[1] if len(sys.argv) > 1 else "stichprobe"
    {"stichprobe": stichprobe, "viertes": viertes, "panel": panel,
     "auswerten": auswerten}[step]()  # fmt: skip
