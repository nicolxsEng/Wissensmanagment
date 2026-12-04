"""Alle Konstanten und Pfade des Projekts (Definitionen siehe plan.md, Abschnitt 5).

Änderungen hier verändern Ergebnisse -> immer in docs/entscheidungen.md protokollieren.
"""

import os
from datetime import UTC, datetime
from pathlib import Path

# --- Pfade
PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = Path(os.environ.get("SOV_RAW_DIR", PROJECT_ROOT.parent / "Datentest")).resolve()
SE_API_SCRIPTS = RAW_DIR / "scripts"  # se_api.py (Stack-Exchange-Key bleibt in RAW_DIR/.env)

DATA_DIR = PROJECT_ROOT / "data"
INTERIM_DIR = DATA_DIR / "interim"
PROCESSED_DIR = DATA_DIR / "processed"
CODING_DIR = PROJECT_ROOT / "coding"
RESULTS_DIR = PROJECT_ROOT / "results"
FIGURES_DIR = PROJECT_ROOT / "figures"
TABLES_DIR = PROJECT_ROOT / "tables"
CONFIG_DIR = PROJECT_ROOT / "config"

QUESTIONS_PARQUET = INTERIM_DIR / "questions.parquet"
ANSWERS_PARQUET = INTERIM_DIR / "answers.parquet"
TEXTS_PARQUET = INTERIM_DIR / "texts.parquet"

# --- Zeitraum (plan.md 5.1, Exposé 4.2)
MONTH = 10
YEARS = list(range(2008, 2027))  # 19 Oktober-Monate
TREND_START = 2015  # Trendvergleich ab 2015
BASE_YEAR = 2022  # letzter voller Monat vor ChatGPT, Index = 100
MAIN_POST_YEAR = 2024  # Hauptvergleichsjahr nach ChatGPT
CONFIRM_YEARS = (2025, 2026)  # nur Bestätigung (kleine Fallzahlen)
PRE_YEARS = [y for y in YEARS if TREND_START <= y <= BASE_YEAR]  # 2015–2022
POST_YEARS = [y for y in YEARS if y > BASE_YEAR]  # 2023–2026
CHATGPT_RELEASE = datetime(2022, 11, 30, tzinfo=UTC)

# --- Antwortverhalten (plan.md 5.2)
ANSWER_WINDOW_HOURS = 7 * 24
FAST_ANSWER_HOURS = 24

# --- Fragetypen und Tags
# Neue Fragetypen: Tag UND gestellt ab Oktober 2025. Beide Tags kommen vorher vereinzelt als
# normale Tags vor (13 Fragen 2008–2020), die bleiben klassisch (D02, Datenprotokoll AP01).
NEW_TYPE_TAGS = frozenset({"advice", "best-practices"})
NEW_TYPE_START = datetime(2025, 10, 1, tzinfo=UTC)
AI_TAGS = frozenset(
    line.strip()
    for line in (CONFIG_DIR / "ai_tags.txt").read_text(encoding="utf-8").splitlines()
    if line.strip() and not line.startswith("#")
)
MIN_TAG_COUNT = 150  # Kandidaten-Tags: >= 150 klassische Fragen im Oktober 2022
N_TAGS_EXPECTED_RAW = 272  # Exposé, rohe Tags
N_TAGS_EXPECTED = 269  # nach Zusammenführen der Synonyme (D15)

# --- Kodierung und Stichproben
SEED = 20261116
TAG_CATEGORIES = ("G", "U", "K")  # Grundlagen, Umgebung, keine
QUESTION_CATEGORIES = ("G", "U", "S")  # Grundlagen, Umgebung, Sonstige
CALIBRATION_N = 30
SAMPLE_YEARS = list(range(2015, 2027))
SAMPLE_PER_YEAR = 50  # 600 Fragen
DOUBLE_CODED_N = 150
CODING_VIEW_MAX_CHARS = 4000
KAPPA_MIN = 0.61  # Landis & Koch (1977): substanziell
MACRO_F1_MIN = 0.70
# Prüfung des Modellkonsenses (D29, seit D30 durch LLM_CHECKER): Stichproben, Kriterium
PRUEF_TAGS_N = 40
PRUEF_FRAGEN_N = 100
PRUEF_GRUPPE_MIN = 0.80  # Anteil der Gruppen-Tags, die die Prüfinstanz genauso einordnet

# --- Gruppenvergleich (AP07)
N_PERMUTATIONS = 10_000
PLACEBO_BASE_YEAR = 2019
PLACEBO_COMPARE_YEAR = 2021

# --- Klassifikation und Themen (AP10, AP11)
CLASSIFY_PER_YEAR = 2000  # 2026: alle klassischen Fragen
TOPIC_PILOT_N = 1000
TOPIC_YEARS = list(range(2015, 2027))  # Titel je Jahr = Anzahl klassischer Fragen 2026
TOPIC_CHECK_TITLES = 10
TOPIC_CHECK_MIN_FIT = 8

# Nur lokale Modelle (D10). Einmal von Hugging Face laden, danach offline. Vor dem ersten
# echten Lauf die Revision (Commit-Hash) eintragen, damit Ergebnisse wiederholbar bleiben.
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"  # BERTopic (AP11)
EMBEDDING_MODEL_ALT = "sentence-transformers/all-mpnet-base-v2"
SETFIT_BASE_MODEL = "sentence-transformers/all-mpnet-base-v2"  # SetFit (AP10)
ZERO_SHOT_MODEL = "MoritzLaurer/deberta-v3-large-zeroshot-v2.0"  # Zero-Shot (AP10)
ZERO_SHOT_MODEL_ALT = "MoritzLaurer/deberta-v3-base-zeroshot-v2.0"  # kleiner, schneller
# Modellname -> Commit-Hash auf Hugging Face. Nachgetragen am 20.11.2026 aus dem lokalen Cache
# (je Modell genau ein Snapshot vorhanden = die in AP10/AP11 benutzte Fassung; BERTopic-Karte
# nennt für MiniLM denselben Hash). Geladen wird nur diese Fassung.
MODEL_REVISIONS: dict[str, str] = {
    "sentence-transformers/all-MiniLM-L6-v2": "1110a243fdf4706b3f48f1d95db1a4f5529b4d41",
    "sentence-transformers/all-mpnet-base-v2": "e8c3b32edf5434bc2275fc9bab85f82640a19130",
    "MoritzLaurer/deberta-v3-large-zeroshot-v2.0": "cf44676c28ba7312e5c5f8f8d2c22b3e0c9cdae2",
    "MoritzLaurer/deberta-v3-base-zeroshot-v2.0": "8e7e5af5983a0ddb1a5b45a38b129ab69e2258e8",
    # AP20 (D39, E5): am 03.12.2026 geladen (Hauptzweig zu diesem Tag), MIT-Lizenz
    "microsoft/deberta-v3-base": "8ccc9b6f36199bec6961081d44eb72fb3f7353f3",
}
TOPIC_N_RANGE = (20, 40)

# --- Themen auf allen Fragen (D37, scripts/20_topics_all.py)
# Vektormodell der Hauptmessung: Qwen3-Embedding-0.6B (Alibaba, 06/2025, Apache 2.0), gleiche
# Familie wie Qwen3.5-9B; fp16 auf der Apple-GPU. Anweisung wie bei Clustering-Aufgaben üblich.
EMBEDDING_MODEL_D37 = "Qwen/Qwen3-Embedding-0.6B"
EMBEDDING_PROMPT_D37 = (
    "Instruct: Identify the topic or theme of the given Stack Overflow question title\nQuery: "
)
MODEL_REVISIONS[EMBEDDING_MODEL_D37] = "97b0c614be4d77ee51c0cef4e5f07c00f9eb65b3"
FASTOPIC_VOCAB = 10_000  # Wörter im Vokabular (topmost Preprocess, englische Stoppwörter)
FASTOPIC_BATCH = 20_000  # low_memory: Optimal Transport je Stapel (sonst dichte N×V-Matrix)
FASTOPIC_EPOCHS = 200  # Standard des Pakets
FASTOPIC_DEVICE = None  # None = automatisch: cuda, mps, cpu (D38); Mac-Lauf 01.12.: mps

# --- TF3 neu: Titel + Fließtext, Modellvergleich vor dem Hauptlauf (D43, AP25–AP27)
# Anweisung für Titel + Text (D37 sprach von „question title“); max. 256 Tokens je Frage
# (gemessen 04.12.: Median 125, 0,15 % länger)
EMBEDDING_PROMPT_D43 = (
    "Instruct: Identify the topic or theme of the given Stack Overflow question\nQuery: "
)
EMBEDDING_MODEL_GTE = "Alibaba-NLP/gte-modernbert-base"  # ModernBERT, 01/2025, Apache 2.0
MODEL_REVISIONS[EMBEDDING_MODEL_GTE] = "e7f32e3c00f91d699e8c43b53106206bcc72bb22"  # 04.12.2026
D43_MAX_SEQ = 256
D43_BODY_CHARS = 500  # Fließtext ohne [CODE] für Vektoren und Prüfung
D43_NAME_BODY_CHARS = 300  # Fließtext je Frage beim Benennen (15 Fragen je Thema)
D43_N_NAMING = 10  # zufällige Fragen zum Benennen zusätzlich zu den 5 typischen
D43_PILOT_N = 100_000  # Modellvergleich: Zufallsstichprobe aller klassischen Fragen 2015–2026
D43_EVAL_N = 400  # Fragen, an denen jeder Kandidat geprüft wird (dieselben für alle)
D43_EVAL_TOPICS = 30  # zufällige Themen je Kandidat für die Prüfung nach D27 (≥ 8/10)
D43_TIE_PP = 0.03  # Gleichstand: Abstand der „richtig eingeordneten“ Fragen < 3 Prozentpunkte
D43_GUARD_PP = 0.10  # wählbar nur mit Trennschärfe ≤ 10 Prozentpunkte unter der besten
D43_CHOICE_OPTIONS = 5  # Wahltest: eigenes Thema + 4 ähnlichste
# D43 Teil B: Hauptmessung, wenn in beiden Zeiträumen (je 500 Prüffragen) mindestens dieser Anteil
# richtig eingeordnet ist (untere Grenze des Pilotintervalls von K8, 70,8 %, abgerundet)
D43_MIN_RICHTIG = 0.70

# --- Sichtbare Antwortende (AP14)
EXPERT_MIN_ANSWERS = 3  # erkennbare Expert:innen: >= 3 Antworten je Gruppe und Oktober
EXPERT_MIN_ANSWERS_ROBUST = (2, 5)  # Gegenproben
TOP_ANSWERER_SHARE = 0.10  # Konzentration: Anteil der Antworten der aktivsten 10 %

# --- Lokale Sprachmodelle als Kodierinstanzen (AP16, D22; Begründung docs/modellwahl.md)
# OLLAMA_HOST darf wie bei Ollama selbst ohne Schema stehen (z. B. "127.0.0.1:11435");
# Projektläufe auf dem PC über scripts/ollama_projekt.ps1 (Standardeinstellungen, AP17)
_OLLAMA_HOST = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
OLLAMA_URL = _OLLAMA_HOST if "://" in _OLLAMA_HOST else f"http://{_OLLAMA_HOST}"
LLM_MODELS = {
    "qwen": "qwen3.5:9b",
    "olmo": "olmo-3:7b-instruct",  # in der Kalibrierung ausgeschieden (D24), nur dokumentiert
    "phi": "phi4:14b",  # Kodierinstanz 2 seit 16.11.2026 (D24)
    "ministral": "ministral-3:14b",  # Prüfinstanz statt menschlicher Prüfung (D30)
    "gemma": "gemma4:12b",  # viertes Modell, prüft die Referenz der TF2-Runde (D40, AP19)
}
LLM_CHECKER = "ministral"  # dritte, unabhängige Modellfamilie; prüft den Konsens (D30)
# Die zwei Kodierinstanzen (Schlüssel aus LLM_MODELS); per Umgebungsvariable überschreibbar
LLM_CODERS = tuple(os.environ.get("SOV_LLM_CODERS", "qwen,phi").split(","))
LLM_PARALLEL = os.environ.get("SOV_LLM_PARALLEL", "0") == "1"  # beide Modelle gleichzeitig?
LLM_NUM_CTX = 4096
LLM_NUM_PREDICT = 512  # Obergrenze der Antwortlänge (Schutz vor Endlosschleifen, 16.11.2026)
LLM_INPUT_MAX_CHARS = 3000  # Fragetext für die Modelle (Titel, Text, Code-Auszug)
PROMPT_DIR = CONFIG_DIR / "prompts"
LLM_DIR = RESULTS_DIR / "llm"

# --- TF2 neu aufgebaut: Text + Tags als Hauptmessung, vorab festgelegt in D39 (AP17–AP24)
TF2_DIR = RESULTS_DIR / "tf2_mixed"
TF2_INTERIM = INTERIM_DIR / "tf2_mixed"
TF2_PROMPT = "fragen_tags"  # Prompt v1 unverändert (D39 Regel 2)
TF2_PROMPT_HASH = "2dfc55201c82"  # Hash des Prompts aus D35; ein anderer Hash bricht ab
TF2_PROJECT_PORT = 11435  # Projekt-Server mit Standardeinstellungen (scripts/ollama_projekt.ps1)
# AP17 Wiedergabe-Prüfung (PC gegen Mac): je Modell 30 Fragen außerhalb der Testmenge
TF2_REPRO_N = 30
TF2_REPRO_SEED = SEED + 17  # Auswahl der 30 Fragen des Trainingsteils für Ministral
TF2_REPRO_MIN_EQUAL = 29  # Akzeptanz: mindestens 29 von 30 Labels wie auf dem Mac
# AP17 Determinismus: kleines SetFit-Modell zweimal in getrennten Prozessen trainieren
TF2_DET_N_TRAIN = 128
TF2_DET_ITERATIONS = 5
# AP19–AP22, vorab festgelegt in D39 (Kriterien: KAPPA_MIN für die Referenz, MACRO_F1_MIN)
TF2_SEED_OFFSET = 200  # Stichprobe je Jahr mit Seed SEED + TF2_SEED_OFFSET + Jahr
TF2_POOL_PER_YEAR = 200  # neuer Trainingspool je Jahr 2015–2026 (+ 450 alte Trainingsfragen)
TF2_HOLDOUT_PER_YEAR = 100  # gesperrte Prüfmenge je Jahr …
TF2_HOLDOUT_PER_YEAR_MAIN = {2022: 200, 2024: 200}  # … außer im Hauptvergleich
TF2_ENCODER = "microsoft/deberta-v3-base"  # Kandidat 3 in AP20 (E5); Revision vor dem Lauf
TF2_CV_FOLDS = 5  # Auswahl nur per Kreuzvalidierung auf dem Trainingspool
TF2_UNSURE_SHARE = 0.10  # „unsicher“: niedrigste kalibrierte Wahrscheinlichkeit im Pool
TF2_PERIODS = ((2015, 2022), (2023, 2024), (2025, 2026))  # Korrektur je Zeitraum (PPI)
TF2_BOOTSTRAP = 2000  # Wiederholungen für die Intervalle der Korrektur
TF2_PANEL = ("qwen", "phi", "ministral")  # Referenz = Mehrheit dieser drei (D39 Regel 3)
TF2_VALIDATOR = "gemma"  # viertes Modell (D40): Google, Apache 2.0, ordnet die Prüfmenge ein
TF2_VALIDATOR_DIGEST = "6114515d63c1"  # Ollama-Digest (Anfang), vor dem Lauf festgelegt (D40)
