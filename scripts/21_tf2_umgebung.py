"""AP17: Rechenumgebung und Wiedergabe für die neue TF2-Runde (D39).

Vorher den Projekt-Server starten (Ollama mit Standardeinstellungen, siehe Skript):
    powershell -ExecutionPolicy Bypass -File scripts/ollama_projekt.ps1 start
    $env:OLLAMA_HOST = "http://127.0.0.1:11435"

uv run python scripts/21_tf2_umgebung.py inventar       # Ollama, Digests, GPU, Pakete
uv run python scripts/21_tf2_umgebung.py wiedergabe     # 3 Modelle je 30 Fragen gegen die Mac-Läufe
uv run python scripts/21_tf2_umgebung.py determinismus  # kleines SetFit zweimal trainieren
uv run python scripts/21_tf2_umgebung.py bericht        # results/tf2_mixed/umgebung.md
uv run python scripts/21_tf2_umgebung.py alle           # alles nacheinander (≈ 5 min)

Verwendet nur Fragen außerhalb der gesperrten Testmenge: die 30 Kalibrierungsfragen (Qwen,
Phi-4; Mac-Lauf `kal-fragen-tags`) und 30 zufällige Fragen des Trainingsteils (Ministral,
Seed config.TF2_REPRO_SEED; Mac-Lauf `pruef-fragen-tags`). Ausgegeben werden nur Summen.

Ausgaben: results/tf2_mixed/umgebung.json, umgebung.md, wiedergabe_<modell>.jsonl;
Abschnitt "pc" in results/llm_modelle.json.
"""

import importlib.metadata
import json
import os
import platform
import statistics
import subprocess
import sys
import time
import urllib.request
import warnings
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse

import polars as pl

from sov import config
from sov.llm import classify_one, load_prompt, model_digests
from sov.repro import compare_labels, compare_runs, latest_labels

OUT = config.TF2_DIR
STATE = OUT / "umgebung.json"
CODED = config.PROCESSED_DIR / "classify_coded_inputs_tags.parquet"
LABELS = config.CODING_DIR / "questions" / "labels_600_tags.csv"
SPLIT = config.CODING_DIR / "questions" / "split.csv"
LLM_MODELLE = config.RESULTS_DIR / "llm_modelle.json"
CATS = list(config.QUESTION_CATEGORIES)
PANEL = ("qwen", "phi", "ministral")
PACKAGES = ("torch", "setfit", "sentence-transformers", "transformers", "scikit-learn", "polars")


def de(x: float, d: int = 2) -> str:
    return f"{x:.{d}f}".replace(".", ",")


def de_sci(x: float) -> str:
    return "0" if x == 0 else f"{x:.1e}".replace(".", ",")


def _load_state() -> dict:
    return json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {}


def _save_state(key: str, value: dict) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    s = _load_state()
    s[key] = value
    STATE.write_text(json.dumps(s, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def _get(path: str) -> dict:
    with urllib.request.urlopen(f"{config.OLLAMA_URL}{path}", timeout=30) as r:
        return json.loads(r.read())


def _project_server() -> bool:
    return urlparse(config.OLLAMA_URL).port == config.TF2_PROJECT_PORT


def _warn_server() -> None:
    if not _project_server():
        print(f"WARNUNG: {config.OLLAMA_URL} ist nicht der Projekt-Server (Port "
              f"{config.TF2_PROJECT_PORT}). Auf dem PC stürzt Phi-4 auf dem Hauptserver ab; "
              "erst scripts/ollama_projekt.ps1 start, dann OLLAMA_HOST setzen.")  # fmt: skip


def _mac_models() -> dict:
    return json.loads(LLM_MODELLE.read_text(encoding="utf-8"))["modelle"]


# ----------------------------------------------------------------------------- inventar
def _gpu() -> dict:
    try:
        out = subprocess.run(
            ["nvidia-smi", "--query-gpu=name,driver_version,memory.total",
             "--format=csv,noheader"],
            capture_output=True, text=True, check=True, timeout=30,
        ).stdout.strip().splitlines()[0]  # fmt: skip
        name, driver, mem = (x.strip() for x in out.split(","))
        return {"name": name, "treiber": driver, "speicher": mem}
    except (OSError, subprocess.SubprocessError, IndexError, ValueError):
        return {}


def _torch() -> dict:
    import torch  # noqa: PLC0415

    from sov.device import torch_device  # noqa: PLC0415

    return {"geraet": torch_device(), "cuda": torch.version.cuda,
            "cudnn": torch.backends.cudnn.version()}  # fmt: skip


def inventar() -> None:
    _warn_server()
    version = _get("/api/version")["version"]
    tags = {m["name"]: m for m in _get("/api/tags")["models"]}
    mac = _mac_models()
    modelle = {}
    for key in PANEL:
        name = config.LLM_MODELS[key]
        m = tags.get(name)
        if m is None:
            raise SystemExit(f"{name} fehlt auf dem Server {config.OLLAMA_URL}")
        det = m.get("details", {})
        modelle[name] = {
            "digest": m["digest"],
            "gleich_wie_mac": m["digest"] == mac[name]["digest"],
            "groesse_bytes": m.get("size"),
            "parameter": det.get("parameter_size", ""),
            "quantisierung": det.get("quantization_level", ""),
            "familie": det.get("family", ""),
        }
    # Ollama-Variablen der Benutzerumgebung (gelten für den Hauptserver, nicht den Projekt-Server)
    haupt = {k: v for k, v in os.environ.items() if k.startswith("OLLAMA_") and k != "OLLAMA_HOST"}
    inv = {
        "stand": datetime.now().strftime("%Y-%m-%d"),
        "rechner": f"{platform.system()} {platform.release()}",
        "ollama_version": version,
        "server": config.OLLAMA_URL,
        "projekt_server": _project_server(),
        "server_einstellungen": "Ollama-Standard; scripts/ollama_projekt.ps1 entfernt "
        "OLLAMA_FLASH_ATTENTION, OLLAMA_KV_CACHE_TYPE (u. a.) nur für den Projekt-Server",
        "variablen_hauptserver": haupt,
        "modelle": modelle,
        "gpu": _gpu(),
        "torch": _torch(),
        "pakete": {p: importlib.metadata.version(p) for p in PACKAGES},
        "python": platform.python_version(),
    }
    _save_state("inventar", inv)
    # llm_modelle.json: Mac-Stand bleibt, PC-Stand kommt als eigener Abschnitt dazu
    d = json.loads(LLM_MODELLE.read_text(encoding="utf-8"))
    d["pc"] = {
        "stand": inv["stand"],
        "zweck": "neue TF2-Runde (D39, AP19); Wiedergabe-Prüfung AP17: "
        "results/tf2_mixed/umgebung.md",
        "ollama_version": version,
        "server": inv["server_einstellungen"],
        "gpu": inv["gpu"],
        "modelle": {n: {k: v for k, v in m.items()} for n, m in modelle.items()},
        "einstellungen": d["einstellungen"],
    }
    LLM_MODELLE.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    for n, m in modelle.items():
        print(f"{n}: Digest {m['digest'][:12]}…, gleich wie Mac: {m['gleich_wie_mac']}")
    print(f"Ollama {version}, GPU {inv['gpu'].get('name', '?')}, Treiber "
          f"{inv['gpu'].get('treiber', '?')}")  # fmt: skip


# ----------------------------------------------------------------------------- wiedergabe
def _items() -> dict[str, list[tuple[str, str]]]:
    """Kalibrierungsfragen (Qwen, Phi-4) und Zufallsauswahl des Trainingsteils (Ministral)."""
    coded = pl.read_parquet(CODED)
    split = pl.read_csv(SPLIT).select("code", pl.col("split").alias("split_datei"))
    cut = config.LLM_INPUT_MAX_CHARS

    def pairs(df: pl.DataFrame) -> list[tuple[str, str]]:
        return [(c, t[:cut]) for c, t in df.select("code", "text").iter_rows()]

    kal = coded.filter(pl.col("set") == "kalibrierung").sort("code")
    train = (
        coded.filter((pl.col("set") == "stichprobe") & (pl.col("split") == "train"))
        .join(split, on="code", how="left")
        .sort("code")
    )
    if (train["split_datei"] != "train").any():
        raise SystemExit("Trainingsteil passt nicht zu split.csv – Abbruch (Testmenge gesperrt)")
    train = train.sample(n=config.TF2_REPRO_N, seed=config.TF2_REPRO_SEED).sort("code")
    return {"qwen": pairs(kal), "phi": pairs(kal), "ministral": pairs(train)}


MAC_RUN = {"qwen": "kal-fragen-tags", "phi": "kal-fragen-tags", "ministral": "pruef-fragen-tags"}
MENGE = {"qwen": "30 Kalibrierungsfragen", "phi": "30 Kalibrierungsfragen",
         "ministral": f"{config.TF2_REPRO_N} zufällige Fragen des Trainingsteils"}  # fmt: skip


def wiedergabe() -> None:
    _warn_server()
    system, phash = load_prompt(config.TF2_PROMPT)
    if phash != config.TF2_PROMPT_HASH:
        raise SystemExit(f"Prompt {config.TF2_PROMPT} hat Hash {phash}, erwartet "
                         f"{config.TF2_PROMPT_HASH} (D39: Prompt unverändert)")  # fmt: skip
    digests = model_digests()
    mac_digest = {n: m["digest"] for n, m in _mac_models().items()}
    items = _items()
    res = {}
    for key in PANEL:
        model = config.LLM_MODELS[key]
        lines = (config.LLM_DIR / f"{MAC_RUN[key]}_{key}.jsonl").read_text(encoding="utf-8")
        mac_all = latest_labels(lines.splitlines(), phash)
        ref = {i: mac_all[i][0] for i, _ in items[key]}
        if {mac_all[i][1] for i, _ in items[key]} != {mac_digest[model]}:
            raise SystemExit(f"Mac-Lauf {MAC_RUN[key]}_{key} stammt nicht vom erwarteten Digest")
        recs = []
        t_start = time.perf_counter()
        for n, (code, text) in enumerate(items[key], 1):
            r = classify_one(model, system, text, CATS)
            recs.append({"id": code, "task": f"wiedergabe-{MAC_RUN[key]}", "model": model,
                         "digest": digests.get(model, "unbekannt"), "prompt": config.TF2_PROMPT,
                         "prompt_hash": phash, "zeit": datetime.now().isoformat(timespec="seconds"),
                         **r})  # fmt: skip
            if n % 10 == 0:
                print(f"  {key}: {n}/{len(items[key])}", flush=True)
        total = time.perf_counter() - t_start
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / f"wiedergabe_{key}.jsonl").write_text(
            "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in recs), encoding="utf-8"
        )
        cmp = compare_labels(ref, {r["id"]: r["kategorie"] for r in recs})
        dauer = [r["dauer_s"] for r in recs[1:] if r["dauer_s"] is not None]  # 1. Frage lädt
        res[key] = {
            "modell": model,
            "menge": MENGE[key],
            "mac_lauf": MAC_RUN[key],
            "digest_pc": digests.get(model, "unbekannt"),
            "digest_mac": mac_digest[model],
            "digest_gleich": digests.get(model) == mac_digest[model],
            **cmp,
            "s_je_frage_median": statistics.median(dauer) if dauer else None,
            "laufzeit_s": round(total, 1),
        }
        print(f"{key}: {cmp['gleich']}/{cmp['n']} gleich wie Mac, ungültig {cmp['ungueltig']}, "
              f"Abweichungen {cmp['abweichungen']}")  # fmt: skip
    _save_state("wiedergabe", {"prompt_hash": phash, "seed_auswahl": config.TF2_REPRO_SEED,
                               "server": config.OLLAMA_URL, "modelle": res})  # fmt: skip


# ----------------------------------------------------------------------------- determinismus
def _det_data() -> tuple[list[str], list[str], list[str], list[str]]:
    """Training: Zufallsauswahl der Konsensfragen des Trainingsteils (D35-Labels);
    Vorhersage: alle Fragen des Trainingsteils. Die Testmenge wird nicht gelesen."""
    coded = pl.read_parquet(CODED).filter(
        (pl.col("set") == "stichprobe") & (pl.col("split") == "train")
    )
    lab = pl.read_csv(LABELS).filter(pl.col("split") == "train").select("code", "label")
    tr = (
        coded.join(lab, on="code")
        .sort("code")
        .sample(n=config.TF2_DET_N_TRAIN, seed=config.TF2_REPRO_SEED)
    )
    pr = coded.sort("code")
    return tr["text"].to_list(), tr["label"].to_list(), pr["code"].to_list(), pr["text"].to_list()


def _base_model() -> tuple[str, str]:
    """Basismodell aus dem lokalen Zwischenspeicher, ohne Download.

    Bevorzugt die in config.MODEL_REVISIONS festgelegte Fassung; liegt sie nicht vor, die
    zwischengespeicherte (für die Prüfung der Wiederholbarkeit unerheblich, wird berichtet).
    -> (Pfad, Revision)
    """
    from huggingface_hub import snapshot_download  # noqa: PLC0415
    from huggingface_hub.errors import LocalEntryNotFoundError  # noqa: PLC0415

    repo = config.SETFIT_BASE_MODEL
    try:
        rev = config.MODEL_REVISIONS[repo]
        return snapshot_download(repo, revision=rev, local_files_only=True), rev
    except (KeyError, LocalEntryNotFoundError):
        path = snapshot_download(repo, local_files_only=True)
        return path, Path(path).name


def _det_run(n: str) -> None:
    """Ein Trainingslauf in einem eigenen Prozess (wird von `determinismus` aufgerufen)."""
    os.environ["HF_HUB_OFFLINE"] = "1"  # nichts herunterladen
    from sov.device import make_deterministic, torch_device  # noqa: PLC0415

    make_deterministic(config.SEED)
    from sov.classify.candidates import SetFitClassifier  # noqa: PLC0415

    x_tr, y_tr, codes, x_pr = _det_data()
    base, rev = _base_model()
    t0 = time.perf_counter()
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        clf = SetFitClassifier(base_model=base, num_iterations=config.TF2_DET_ITERATIONS)
        clf.fit(x_tr, y_tr)
        labels = clf.predict(x_pr)
        proba = clf.model.predict_proba(x_pr, as_numpy=True)
    det_warn = sorted({str(x.message)[:120] for x in w if "determinis" in str(x.message)})
    classes = [str(c) for c in clf.model.model_head.classes_]
    df = pl.DataFrame({"code": codes, "label": labels}).with_columns(
        [pl.Series(f"p_{c}", proba[:, i].astype(float)) for i, c in enumerate(classes)]
    )
    config.TF2_INTERIM.mkdir(parents=True, exist_ok=True)
    df.write_parquet(config.TF2_INTERIM / f"determinismus_{n}.parquet")
    meta = {"geraet": torch_device(), "laufzeit_s": round(time.perf_counter() - t0, 1),
            "klassen": classes, "warnungen_determinismus": det_warn, **clf.params,
            "base_model": config.SETFIT_BASE_MODEL, "revision": rev}  # fmt: skip
    (config.TF2_INTERIM / f"determinismus_{n}.json").write_text(
        json.dumps(meta, ensure_ascii=False), encoding="utf-8"
    )


def determinismus() -> None:
    for n in ("1", "2"):
        print(f"  Trainingslauf {n} (eigener Prozess) …", flush=True)
        subprocess.run([sys.executable, __file__, "_det-lauf", n], check=True)
    a, b = (pl.read_parquet(config.TF2_INTERIM / f"determinismus_{n}.parquet") for n in "12")
    meta = [json.loads((config.TF2_INTERIM / f"determinismus_{n}.json").read_text("utf-8"))
            for n in "12"]  # fmt: skip
    pcols = [c for c in a.columns if c.startswith("p_")]
    if a["code"].to_list() != b["code"].to_list():
        raise SystemExit("Läufe haben verschiedene Fragen")
    cmp = compare_runs(a["label"].to_list(), b["label"].to_list(),
                       a.select(pcols).rows(), b.select(pcols).rows())  # fmt: skip
    res = {
        "modell": config.SETFIT_BASE_MODEL,
        "revision": meta[0]["revision"],
        "revision_festgelegt": config.MODEL_REVISIONS.get(config.SETFIT_BASE_MODEL),
        "n_training": config.TF2_DET_N_TRAIN,
        "iterationen": config.TF2_DET_ITERATIONS,
        "seed": config.SEED,
        "seed_auswahl": config.TF2_REPRO_SEED,
        "geraet": meta[0]["geraet"],
        "laufzeit_s": [m["laufzeit_s"] for m in meta],
        "warnungen_determinismus": sorted(set(meta[0]["warnungen_determinismus"])
                                          | set(meta[1]["warnungen_determinismus"])),
        **cmp,
    }  # fmt: skip
    _save_state("determinismus", res)
    print(f"Determinismus: {cmp['labels_gleich']}/{cmp['n']} Labels gleich, größte Abweichung "
          f"der Wahrscheinlichkeiten {cmp['max_abweichung_wahrscheinlichkeit']:.2e}, "
          f"bitgleich: {cmp['bitgleich']}")  # fmt: skip


# ----------------------------------------------------------------------------- bericht
NAME = {"qwen": "Qwen3.5-9B", "phi": "Phi-4 14B", "ministral": "Ministral 3 14B"}


def acceptance(s: dict) -> dict[str, bool]:
    w = s["wiedergabe"]["modelle"]
    ok = {
        "0 ungültige Antworten": all(w[k]["ungueltig"] == 0 for k in PANEL),
        f"Phi-4 ≥ {config.TF2_REPRO_MIN_EQUAL}/{config.TF2_REPRO_N} gleich wie Mac":
            w["phi"]["gleich"] >= config.TF2_REPRO_MIN_EQUAL,
        f"Ministral ≥ {config.TF2_REPRO_MIN_EQUAL}/{config.TF2_REPRO_N} gleich wie Mac":
            w["ministral"]["gleich"] >= config.TF2_REPRO_MIN_EQUAL,
        "zweimaliges Training ergibt identische Vorhersagen": s["determinismus"]["bitgleich"],
    }  # fmt: skip
    if w["qwen"]["digest_gleich"]:
        ok[f"Qwen ≥ {config.TF2_REPRO_MIN_EQUAL}/{config.TF2_REPRO_N} gleich wie Mac"] = (
            w["qwen"]["gleich"] >= config.TF2_REPRO_MIN_EQUAL
        )
    return ok


def bericht() -> None:
    s = _load_state()
    inv, w, det = s["inventar"], s["wiedergabe"], s["determinismus"]
    ok = acceptance(s)
    secs = [w["modelle"][k]["s_je_frage_median"] for k in PANEL]
    ap19_h = 4250 * sum(secs) / 3600
    lines = [
        "# AP17: Rechenumgebung und Wiedergabe (TF2, D39)",
        "",
        f"Erzeugt: {datetime.now().strftime('%d.%m.%Y %H:%M')} von "
        "`scripts/21_tf2_umgebung.py`. Nur Fragen außerhalb der gesperrten Testmenge; nur "
        "Summen.",
        "",
        "## Akzeptanz",
        "",
        *[f"- {'☑' if v else '☐'} {k}" for k, v in ok.items()],
        "",
        "## Rechner und Server",
        "",
        f"- {inv['rechner']}, GPU {inv['gpu'].get('name', '?')} "
        f"({inv['gpu'].get('speicher', '?')}), Treiber {inv['gpu'].get('treiber', '?')}; "
        f"PyTorch {inv['pakete']['torch']} (CUDA {inv['torch']['cuda']}), Gerät "
        f"`{inv['torch']['geraet']}`; Python {inv['python']}.",
        f"- Ollama {inv['ollama_version']} über `{inv['server']}` "
        f"({'Projekt-Server' if inv['projekt_server'] else 'NICHT der Projekt-Server'}). "
        f"{inv['server_einstellungen']}.",
        "- Variablen der Benutzerumgebung (gelten nur für den Hauptserver): "
        + (", ".join(f"`{k}={v}`" for k, v in sorted(inv["variablen_hauptserver"].items()))
           or "keine") + ".",
        "- Pakete: " + ", ".join(f"{k} {v}" for k, v in inv["pakete"].items()) + ".",
        "",
        "| Modell | Digest PC | Digest Mac | gleich |",
        "|---|---|---|---|",
    ]  # fmt: skip
    for k in PANEL:
        m = w["modelle"][k]
        lines.append(f"| {NAME[k]} | `{m['digest_pc'][:12]}` | `{m['digest_mac'][:12]}` | "
                     f"{'ja' if m['digest_gleich'] else '**nein**'} |")  # fmt: skip
    lines += [
        "",
        "## Wiedergabe der Labels (PC gegen Mac)",
        "",
        f"Prompt `{config.TF2_PROMPT}` (Hash `{w['prompt_hash']}`), Temperatur 0, Seed "
        f"{config.SEED}, Eingabe wie D35 (Titel, Tags, Text, Code-Auszug; kein Jahr, kein Score).",
        "",
        "| Modell | Fragen | gleich wie Mac | ungültig | Abweichungen (Mac→PC) | s je Frage |",
        "|---|---|---|---|---|---|",
    ]
    for k in PANEL:
        m = w["modelle"][k]
        ab = ", ".join(f"{a} {n}" for a, n in m["abweichungen"].items()) or "–"
        lines.append(f"| {NAME[k]} | {m['menge']} | {m['gleich']}/{m['n']} | {m['ungueltig']} | "
                     f"{ab} | {de(m['s_je_frage_median'])} |")  # fmt: skip
    q = w["modelle"]["qwen"]
    lines += [
        "",
        "- Mac-Läufe: `results/llm/kal-fragen-tags_{qwen,phi}.jsonl`, "
        "`results/llm/pruef-fragen-tags_ministral.jsonl`; PC-Antworten: "
        "`results/tf2_mixed/wiedergabe_*.jsonl`.",
        "- Qwen läuft auf dem PC mit einem anderen Digest als auf dem Mac; das Ergebnis wird "
        "deshalb nur berichtet (kein Kriterium)." if not q["digest_gleich"] else
        "- Alle drei Digests sind gleich wie auf dem Mac.",
        "- „Gleich wie Mac“ heißt: dieselbe Einordnung wie im früheren Lauf desselben Modells, "
        "nicht „richtig“.",
        f"- Laufzeit AP19 hochgerechnet (4.250 Fragen × 3 Modelle, Median je Frage): "
        f"≈ {de(ap19_h, 1)} h.",
        "",
        "## Wiederholbares Training",
        "",
        f"SetFit `{det['modell']}` (Rev. `{str(det['revision'])[:7]}`"
        + (f", nicht die festgelegte `{str(det['revision_festgelegt'])[:7]}`, die auf dem PC "
           "nicht vorliegt" if det["revision"] != det["revision_festgelegt"] else "")
        + "), "
        f"{det['n_training']} Konsensfragen des Trainingsteils (D35-Labels, Auswahl Seed "
        f"{det['seed_auswahl']}), {det['iterationen']} Iterationen, Seed {det['seed']}, Gerät "
        f"`{det['geraet']}`; zwei Läufe in getrennten Prozessen mit "
        "`sov.device.make_deterministic`; Vorhersage auf allen "
        f"{det['n']} Fragen des Trainingsteils.",
        "",
        f"- Labels gleich: {det['labels_gleich']}/{det['n']}; größte Abweichung der "
        f"Wahrscheinlichkeiten: {de_sci(det['max_abweichung_wahrscheinlichkeit'])}; bitgleich: "
        f"{'ja' if det['bitgleich'] else 'nein'}.",
        f"- Laufzeit je Lauf: {', '.join(de(x, 1) for x in det['laufzeit_s'])} s.",
        "- Warnungen zu nicht deterministischen Operationen: "
        + ("; ".join(f"„{x}“" for x in det["warnungen_determinismus"]) or "keine") + ".",
        "",
        "## Nicht geprüft",
        "",
        "- Wiedergabe nur an 30 Fragen je Modell; der volle Vergleich (450 alte Trainingsfragen) "
        "folgt in AP19.",
        "- Ob ein Mac-Lauf mit dem neuen Qwen-Digest dieselben Labels gäbe (der PC-Digest ist auf "
        "dem Mac nicht vorhanden).",
        *(["- Training mit der festgelegten Fassung des Basismodells: Sie liegt auf dem PC nicht "
           "vor und muss vor AP20 einmal von Hugging Face geladen werden (oder die Festlegung "
           "wird begründet geändert)."] if det["revision"] != det["revision_festgelegt"] else []),
        "",
    ]  # fmt: skip
    (OUT / "umgebung.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


STEPS = {"inventar": inventar, "wiedergabe": wiedergabe, "determinismus": determinismus,
         "bericht": bericht}  # fmt: skip


def main() -> None:
    args = sys.argv[1:]
    if args[:1] == ["_det-lauf"]:
        _det_run(args[1])
        return
    if not args or args[0] not in [*STEPS, "alle"]:
        raise SystemExit(f"Schritt angeben: {', '.join(STEPS)} oder alle")
    for name in STEPS if args[0] == "alle" else [args[0]]:
        print(f"== {name}")
        STEPS[name]()


if __name__ == "__main__":
    main()
