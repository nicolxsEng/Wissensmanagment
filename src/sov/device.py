"""Rechengerät für PyTorch-Modelle (SetFit, Zero-Shot, Sentence-Transformer).

Reihenfolge: NVIDIA-GPU (`cuda`), Apple-GPU (`mps`), sonst CPU (D38).
`make_deterministic` sorgt dafür, dass ein Training bei gleichem Seed dieselben Gewichte und
Vorhersagen ergibt (AP17, D39).
"""

import os
import random

from sov import config

# cuBLAS braucht einen festen Arbeitsspeicher, sonst sind Matrixprodukte auf der GPU nicht
# wiederholbar; der Wert muss gesetzt sein, bevor cuBLAS zum ersten Mal benutzt wird.
CUBLAS_WORKSPACE = ":4096:8"


def torch_device() -> str:
    import torch  # noqa: PLC0415

    if torch.cuda.is_available():
        return "cuda"
    if torch.backends.mps.is_available():
        return "mps"
    return "cpu"


def make_deterministic(seed: int = config.SEED) -> None:
    """Feste Seeds und deterministische Rechenwege für PyTorch, NumPy und `random`.

    Vor dem ersten Rechenschritt auf der GPU aufrufen (am besten am Anfang des Skripts).
    Operationen ohne deterministische Umsetzung geben eine Warnung aus, statt abzubrechen;
    ob zwei Läufe gleich sind, prüft `scripts/21_tf2_umgebung.py determinismus`.
    """
    os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", CUBLAS_WORKSPACE)
    import numpy as np  # noqa: PLC0415
    import torch  # noqa: PLC0415

    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
    torch.use_deterministic_algorithms(True, warn_only=True)
    torch.backends.cudnn.benchmark = False
    torch.backends.cudnn.deterministic = True
