"""AP17: wiederholbares Training (sov.device.make_deterministic)."""

import os

import pytest

torch = pytest.importorskip("torch")

from sov.device import CUBLAS_WORKSPACE, make_deterministic, torch_device  # noqa: E402


@pytest.fixture
def restore_torch():
    yield
    torch.use_deterministic_algorithms(False)
    torch.backends.cudnn.deterministic = False


def _train(seed: int) -> tuple[torch.Tensor, torch.Tensor]:
    """Kleines Netz auf Zufallsdaten, 20 Schritte; gibt Gewichte und Vorhersagen zurück."""
    make_deterministic(seed)
    x = torch.randn(64, 8)
    y = torch.randint(0, 3, (64,))
    model = torch.nn.Sequential(torch.nn.Linear(8, 16), torch.nn.ReLU(), torch.nn.Linear(16, 3))
    opt = torch.optim.SGD(model.parameters(), lr=0.1)
    for _ in range(20):
        opt.zero_grad()
        torch.nn.functional.cross_entropy(model(x), y).backward()
        opt.step()
    with torch.no_grad():
        return model[0].weight.clone(), model(x).softmax(dim=1)


def test_same_seed_gives_identical_training(restore_torch):
    w1, p1 = _train(7)
    w2, p2 = _train(7)
    assert torch.equal(w1, w2)
    assert torch.equal(p1, p2)


def test_other_seed_gives_other_weights(restore_torch):
    w1, _ = _train(7)
    w2, _ = _train(8)
    assert not torch.equal(w1, w2)


def test_settings_are_set(restore_torch):
    make_deterministic(1)
    assert os.environ["CUBLAS_WORKSPACE_CONFIG"] == CUBLAS_WORKSPACE
    assert torch.are_deterministic_algorithms_enabled()
    assert torch.backends.cudnn.benchmark is False


def test_torch_device_is_known():
    assert torch_device() in {"cuda", "mps", "cpu"}
