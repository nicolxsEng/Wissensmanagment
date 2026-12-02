"""Rechengerät für PyTorch-Modelle (SetFit, Zero-Shot, Sentence-Transformer).

Reihenfolge: NVIDIA-GPU (`cuda`), Apple-GPU (`mps`), sonst CPU (D34).
"""


def torch_device() -> str:
    import torch  # noqa: PLC0415

    if torch.cuda.is_available():
        return "cuda"
    if torch.backends.mps.is_available():
        return "mps"
    return "cpu"
