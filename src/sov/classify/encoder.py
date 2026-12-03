"""AP20 (D39 Regel 6, E5): feinabgestimmtes DeBERTa-v3-base aus weichen Labels.

Einstellungen vorab festgelegt: 512 Token, 3 Epochen, Lernrate 2e-5, Batch 16, Klassengewichte
(n / (K · n_k) aus den Mehrheitslabels). Ziel je Frage = Stimmenanteile des Panels (z. B. 2/3 G,
1/3 U); Verlust = gewichtete Kreuzentropie gegen diese Anteile. AdamW mit Gewichtsabfall 0,01,
linearer Abfall der Lernrate nach 10 % Aufwärmphase, Gradienten auf Norm 1 begrenzt (Standard
für BERT-artige Modelle). Training mit `sov.device.make_deterministic`, in bfloat16 auf der
GPU; Vorhersage in float32. Schnittstelle wie die anderen Kandidaten: fit, predict, predict_proba.
"""

import math
from pathlib import Path

import numpy as np

from sov import config
from sov.device import make_deterministic, torch_device

CATS = list(config.QUESTION_CATEGORIES)


def class_weights(labels: list[str], cats: list[str] = CATS) -> np.ndarray:
    """Ausgewogene Klassengewichte n / (K · n_k); fehlende Klassen bekommen Gewicht 1."""
    y = np.asarray(labels)
    n, k = len(y), len(cats)
    return np.array([n / (k * (y == c).sum()) if (y == c).any() else 1.0 for c in cats])


def one_hot(labels: list[str], cats: list[str] = CATS) -> np.ndarray:
    out = np.zeros((len(labels), len(cats)))
    for i, lab in enumerate(labels):
        out[i, cats.index(lab)] = 1.0
    return out


class DebertaSoft:
    name = "deberta"

    def __init__(
        self,
        base_model: str = config.TF2_ENCODER,
        max_length: int = 512,
        epochs: int = 3,
        lr: float = 2e-5,
        batch_size: int = 16,
        weight_decay: float = 0.01,
        warmup: float = 0.1,
        seed: int = config.SEED,
        device: str | None = None,
    ):
        self.params = {"base_model": base_model,
                       "revision": config.MODEL_REVISIONS.get(base_model),
                       "max_length": max_length, "epochs": epochs, "lr": lr,
                       "batch_size": batch_size, "weight_decay": weight_decay,
                       "warmup": warmup, "seed": seed,
                       "verlust": "gewichtete Kreuzentropie gegen Stimmenanteile",
                       "rechnen": "Training bfloat16, Vorhersage float32",
                       # 03.12.2026: bei 16 × 512 Token reichen 16 GB Grafikspeicher sonst nicht;
                       # Windows lagert dann in den Arbeitsspeicher aus (sehr langsam).
                       # Gleiche Rechnung, Zwischenergebnisse werden neu berechnet statt
                       # gespeichert; Einstellungen (Batch, Länge, Epochen) bleiben gleich.
                       "gradient_checkpointing": True}  # fmt: skip
        self.device = device
        self.model = None
        self.tok = None

    # ------------------------------------------------------------------ Hilfen
    def _dev(self) -> str:
        return self.device or torch_device()

    def _autocast(self):
        import torch  # noqa: PLC0415

        dev = self._dev()
        if dev == "cpu":
            return torch.autocast("cpu", enabled=False)
        return torch.autocast(dev, dtype=torch.bfloat16)

    def _batch(self, enc: dict, idx: list[int]):
        feats = [{"input_ids": enc["input_ids"][i], "attention_mask": enc["attention_mask"][i]}
                 for i in idx]  # fmt: skip
        return self.tok.pad(feats, return_tensors="pt").to(self._dev())

    # ------------------------------------------------------------------ Training
    def fit(self, texts: list[str], labels: list[str], soft: np.ndarray | None = None):
        import torch  # noqa: PLC0415
        from transformers import (  # noqa: PLC0415
            AutoModelForSequenceClassification,
            AutoTokenizer,
            get_linear_schedule_with_warmup,
        )

        p = self.params
        make_deterministic(p["seed"])
        dev = self._dev()
        self.tok = AutoTokenizer.from_pretrained(p["base_model"], revision=p["revision"])
        # Gewichte in float32 laden: der Checkpoint liegt in float16 vor, und transformers ≥ 5
        # übernimmt sonst diesen Typ; Training mit float16-Gewichten läuft in NaN.
        self.model = AutoModelForSequenceClassification.from_pretrained(
            p["base_model"], revision=p["revision"], num_labels=len(CATS), dtype=torch.float32
        ).to(dev)
        if p["gradient_checkpointing"]:  # transformers ≥ 5: neuer Name, alter bleibt bis v6
            enable = getattr(self.model, "activation_checkpointing_enable", None)
            (enable or self.model.gradient_checkpointing_enable)()
        enc = self.tok(texts, truncation=True, max_length=p["max_length"])
        target = torch.tensor(one_hot(labels) if soft is None else soft, dtype=torch.float32)
        w = torch.tensor(class_weights(labels), dtype=torch.float32, device=dev)
        n, bs = len(texts), p["batch_size"]
        total = math.ceil(n / bs) * p["epochs"]
        no_decay = ("bias", "LayerNorm.weight")
        groups = [
            {"params": [x for nm, x in self.model.named_parameters()
                        if not any(k in nm for k in no_decay)], "weight_decay": p["weight_decay"]},
            {"params": [x for nm, x in self.model.named_parameters()
                        if any(k in nm for k in no_decay)], "weight_decay": 0.0},
        ]  # fmt: skip
        opt = torch.optim.AdamW(groups, lr=p["lr"])
        sched = get_linear_schedule_with_warmup(opt, int(p["warmup"] * total), total)
        gen = torch.Generator().manual_seed(p["seed"])
        self.model.train()
        for _ in range(p["epochs"]):
            perm = torch.randperm(n, generator=gen).tolist()
            for b in range(0, n, bs):
                idx = perm[b : b + bs]
                batch = self._batch(enc, idx)
                with self._autocast():
                    logits = self.model(**batch).logits
                logp = torch.log_softmax(logits.float(), dim=-1)
                q = target[idx].to(dev) * w
                loss = -(q * logp).sum() / q.sum()
                loss.backward()
                torch.nn.utils.clip_grad_norm_(self.model.parameters(), 1.0)
                opt.step()
                sched.step()
                opt.zero_grad(set_to_none=True)
        self.model.eval()
        return self

    # ------------------------------------------------------------------ Vorhersage
    def predict_logits(self, texts: list[str], batch_size: int = 64) -> np.ndarray:
        import torch  # noqa: PLC0415

        enc = self.tok(texts, truncation=True, max_length=self.params["max_length"])
        order = np.argsort([len(x) for x in enc["input_ids"]], kind="stable")
        out = np.zeros((len(texts), len(CATS)), dtype=np.float32)
        with torch.inference_mode():
            for b in range(0, len(order), batch_size):
                idx = order[b : b + batch_size].tolist()
                # Vorhersage in float32: das Ergebnis je Frage hängt dann praktisch nicht davon ab,
                # mit welchen anderen Fragen sie in einem Stapel liegt (Wiedergabe AP21)
                logits = self.model(**self._batch(enc, idx)).logits
                out[idx] = logits.float().cpu().numpy()
        return out

    def predict_proba(self, texts: list[str]) -> np.ndarray:
        z = self.predict_logits(texts)
        z = z - z.max(axis=1, keepdims=True)
        e = np.exp(z)
        return e / e.sum(axis=1, keepdims=True)

    def predict(self, texts: list[str]) -> list[str]:
        return [CATS[i] for i in self.predict_proba(texts).argmax(axis=1)]

    # ------------------------------------------------------------------ Speichern
    def save(self, path: Path) -> None:
        path.mkdir(parents=True, exist_ok=True)
        self.model.save_pretrained(path)
        self.tok.save_pretrained(path)

    @classmethod
    def load(cls, path: Path, device: str | None = None) -> "DebertaSoft":
        import torch  # noqa: PLC0415
        from transformers import AutoModelForSequenceClassification, AutoTokenizer  # noqa: PLC0415

        obj = cls(device=device)
        obj.tok = AutoTokenizer.from_pretrained(path)
        obj.model = AutoModelForSequenceClassification.from_pretrained(
            path, dtype=torch.float32).to(obj._dev())  # fmt: skip
        obj.model.eval()
        return obj
