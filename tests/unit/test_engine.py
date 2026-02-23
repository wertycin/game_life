import torch

from src.sim.device import select_device_from_env
from src.sim.engine import step_grid


def _grid_from_cells(*, w: int, h: int, cells: set[tuple[int, int]]) -> torch.Tensor:
    g = torch.zeros((h, w), dtype=torch.uint8, device="cpu")
    for x, y in cells:
        g[y, x] = 1
    return g


def _cells_from_grid(g: torch.Tensor) -> set[tuple[int, int]]:
    nz = torch.nonzero(g.to(dtype=torch.uint8), as_tuple=False)
    return {(int(x), int(y)) for y, x in nz.tolist()}


def test_step_rules_known_patterns_block_and_blinker():
    # Still life: 2x2 block remains unchanged.
    g = _grid_from_cells(w=6, h=6, cells={(2, 2), (3, 2), (2, 3), (3, 3)})
    g2 = step_grid(g)
    assert _cells_from_grid(g2) == {(2, 2), (3, 2), (2, 3), (3, 3)}

    # Oscillator: blinker flips orientation.
    b0 = _grid_from_cells(w=5, h=5, cells={(2, 1), (2, 2), (2, 3)})
    b1 = step_grid(b0)
    assert _cells_from_grid(b1) == {(1, 2), (2, 2), (3, 2)}
    b2 = step_grid(b1)
    assert _cells_from_grid(b2) == {(2, 1), (2, 2), (2, 3)}


def test_step_rules_glider_moves_diagonally():
    # Classic glider in a 10x10 grid should translate down-right after 4 steps.
    start = {(1, 0), (2, 1), (0, 2), (1, 2), (2, 2)}
    g = _grid_from_cells(w=10, h=10, cells=start)
    for _ in range(4):
        g = step_grid(g)

    expected = {(x + 1, y + 1) for (x, y) in start}
    assert _cells_from_grid(g) == expected


def test_determinism_across_cpu_only_runs():
    start = {(1, 0), (2, 1), (0, 2), (1, 2), (2, 2)}
    a = _grid_from_cells(w=20, h=20, cells=start)
    b = _grid_from_cells(w=20, h=20, cells=start)

    for _ in range(25):
        a = step_grid(a)
        b = step_grid(b)

    assert torch.equal(a, b)


def test_compute_mode_selection_and_gpu_to_cpu_fallback(monkeypatch):
    monkeypatch.setattr(torch.cuda, "is_available", lambda: False)

    sel = select_device_from_env({"GAME_LIFE_COMPUTE": "gpu"})
    assert sel.requested == "gpu"
    assert sel.effective == "cpu"
    assert sel.device.type == "cpu"
    assert sel.notice is not None and "GPU requested" in sel.notice

    sel2 = select_device_from_env({"GAME_LIFE_COMPUTE": "cpu"})
    assert sel2.requested == "cpu"
    assert sel2.effective == "cpu"
    assert sel2.device.type == "cpu"

