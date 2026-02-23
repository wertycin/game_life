import pytest

from src.sim.device import DeviceSelection
from src.state.store import Store, ValidationError


def _cpu_selection() -> DeviceSelection:
    import torch

    return DeviceSelection(requested="cpu", effective="cpu", device=torch.device("cpu"), notice=None)


def test_applying_preset_resets_generation_and_sets_grid():
    store = Store(compute=_cpu_selection(), w=10, h=10)
    store.step_once()
    assert store.snapshot().generation == 1

    store.apply_preset(name="glider")
    snap = store.snapshot()
    assert snap.generation == 0

    # Glider coordinates are defined in presets.py
    assert int(snap.grid[0, 1].item()) == 1
    assert int(snap.grid[1, 2].item()) == 1
    assert int(snap.grid[2, 0].item()) == 1


def test_preset_that_does_not_fit_is_rejected_and_state_unchanged():
    store = Store(compute=_cpu_selection(), w=2, h=2)
    before = store.read_model()

    with pytest.raises(ValidationError) as e:
        store.apply_preset(name="glider")
    assert e.value.code == "PRESET_DOES_NOT_FIT"

    after = store.read_model()
    assert after == before

