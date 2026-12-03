"""AP20/AP21 (D39): gespeicherte Endmodelle laden und kalibriert anwenden.

Die Temperatur und die Schwelle „unsicher“ stammen aus der Kreuzvalidierung auf dem Pool
(`results/tf2_mixed/auswahl.json`), nie aus der Prüfmenge.
"""

import json

import numpy as np

from sov import config
from sov.calibration import softmax, to_logits, unsure_mask

MODELS = config.TF2_INTERIM / "modelle"


def load_final(name: str):
    from sov.classify.candidates import SetFitClassifier, TfidfLogReg  # noqa: PLC0415
    from sov.classify.encoder import DebertaSoft  # noqa: PLC0415
    from sov.device import torch_device  # noqa: PLC0415

    d = MODELS / name
    if name == "tfidf":
        import joblib  # noqa: PLC0415

        m = TfidfLogReg()
        m.pipe = joblib.load(d / "pipe.joblib")
        return m
    if name == "setfit":
        from setfit import SetFitModel  # noqa: PLC0415

        m = SetFitClassifier()
        m.model = SetFitModel.from_pretrained(str(d), device=torch_device())
        return m
    return DebertaSoft.load(d)


def selection() -> dict:
    return json.loads((config.TF2_DIR / "auswahl.json").read_text(encoding="utf-8"))


def calibrate(probs: np.ndarray, cal: dict) -> tuple[np.ndarray, np.ndarray]:
    """Rohe Wahrscheinlichkeiten -> (kalibrierte Wahrscheinlichkeiten, unsicher)."""
    pc = softmax(to_logits(probs), cal["temperatur"])
    return pc, unsure_mask(pc.max(axis=1), cal["schwelle_unsicher"])
