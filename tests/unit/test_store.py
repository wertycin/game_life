import pytest

from src.sim.device import DeviceSelection
from src.state.store import ConflictError, Store, ValidationError


def _cpu_selection() -> DeviceSelection:
    # Keep tests CPU-only and deterministic.
    import torch

    return DeviceSelection(requested="cpu", effective="cpu", device=torch.device("cpu"), notice=None)


def test_speed_bounds_1_to_60():
    store = Store(compute=_cpu_selection())
    store.set_speed(1)
    store.set_speed(60)

    with pytest.raises(ValidationError) as e1:
        store.set_speed(0)
    assert e1.value.code == "INVALID_SPEED"

    with pytest.raises(ValidationError) as e2:
        store.set_speed(61)
    assert e2.value.code == "INVALID_SPEED"


def test_state_read_model_includes_stable_grid_dimensions():
    store = Store(compute=_cpu_selection(), w=7, h=9)
    model = store.read_model()
    assert model["grid"]["w"] == 7
    assert model["grid"]["h"] == 9


def test_resize_crops_and_preserves_in_bounds_cells():
    store = Store(compute=_cpu_selection(), w=5, h=5)
    store.set_cell_alive(x=0, y=0)
    store.set_cell_alive(x=4, y=4)
    store.set_cell_alive(x=2, y=3)

    store.resize(w=3, h=4)
    snap = store.snapshot()
    assert snap.w == 3
    assert snap.h == 4
    assert int(snap.grid[0, 0].item()) == 1
    assert int(snap.grid[3, 2].item()) == 1
    # (4,4) got cropped away
    assert int(snap.grid.sum().item()) == 2


def test_toggle_set_alive_set_dead_update_grid():
    store = Store(compute=_cpu_selection(), w=4, h=4)
    assert int(store.snapshot().grid.sum().item()) == 0

    store.toggle_cell(x=1, y=1)
    assert int(store.snapshot().grid[1, 1].item()) == 1

    store.set_cell_dead(x=1, y=1)
    assert int(store.snapshot().grid[1, 1].item()) == 0

    store.set_cell_alive(x=2, y=3)
    assert int(store.snapshot().grid[3, 2].item()) == 1


def test_out_of_bounds_edits_are_rejected():
    store = Store(compute=_cpu_selection(), w=3, h=3)
    with pytest.raises(ValidationError) as e:
        store.toggle_cell(x=3, y=0)
    assert e.value.code == "OUT_OF_BOUNDS"

    with pytest.raises(ValidationError) as e2:
        store.set_cell_alive(x=-1, y=0)
    assert e2.value.code == "OUT_OF_BOUNDS"


def test_edits_while_running_are_rejected():
    store = Store(compute=_cpu_selection(), w=3, h=3)
    store.play()
    with pytest.raises(ConflictError) as e:
        store.toggle_cell(x=0, y=0)
    assert e.value.code == "RUNNING"


def test_resize_while_running_auto_pauses():
    store = Store(compute=_cpu_selection(), w=5, h=5)
    store.play()
    store.resize(w=6, h=6, auto_pause_if_running=True)
    assert store.snapshot().status == "Paused"


def test_apply_preset_while_running_is_rejected_without_state_change():
    store = Store(compute=_cpu_selection(), w=10, h=10)
    before = store.snapshot()
    store.play()
    with pytest.raises(ConflictError) as e:
        store.apply_preset(name="glider")
    assert e.value.code == "RUNNING"
    after = store.snapshot()
    assert after.status == "Running"
    assert after.generation == before.generation
    assert after.w == before.w and after.h == before.h
    assert after.speed_sps == before.speed_sps
    assert after.selected_preset == before.selected_preset
    import torch

    assert torch.equal(after.grid, before.grid)

