from __future__ import annotations

import torch
import torch.nn.functional as F


def step_grid(grid: torch.Tensor) -> torch.Tensor:
    """
    Compute exactly one Game of Life step on a finite W×H grid.

    Semantics:
    - grid is shaped (H, W)
    - out-of-bounds is dead (no wrap)
    - output is uint8 {0,1} on same device
    """
    if grid.ndim != 2:
        raise ValueError("grid must be 2D (H, W)")

    h, w = int(grid.shape[0]), int(grid.shape[1])
    if h <= 0 or w <= 0:
        raise ValueError("grid must have positive shape")

    g = grid.to(dtype=torch.int16)
    p = F.pad(g, (1, 1, 1, 1), mode="constant", value=0)

    n = (
        p[0:h, 0:w]
        + p[0:h, 1 : w + 1]
        + p[0:h, 2 : w + 2]
        + p[1 : h + 1, 0:w]
        + p[1 : h + 1, 2 : w + 2]
        + p[2 : h + 2, 0:w]
        + p[2 : h + 2, 1 : w + 1]
        + p[2 : h + 2, 2 : w + 2]
    )

    alive = g == 1
    next_alive = (alive & ((n == 2) | (n == 3))) | (~alive & (n == 3))
    return next_alive.to(dtype=torch.uint8)

