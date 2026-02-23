from __future__ import annotations

from dataclasses import dataclass

import torch


@dataclass(frozen=True)
class Preset:
    name: str
    live_cells: tuple[tuple[int, int], ...]  # (x, y) within preset's own coordinates


def _preset_catalog() -> dict[str, Preset]:
    # Coordinates assume origin at (0,0) in the top-left.
    return {
        "empty": Preset(name="empty", live_cells=()),
        "glider": Preset(
            name="glider",
            live_cells=((1, 0), (2, 1), (0, 2), (1, 2), (2, 2)),
        ),
        "pulsar": Preset(
            name="pulsar",
            live_cells=tuple(
                (x, y)
                for x, y in [
                    # A 13x13 pulsar centered-ish at origin.
                    (2, 0),
                    (3, 0),
                    (4, 0),
                    (8, 0),
                    (9, 0),
                    (10, 0),
                    (0, 2),
                    (5, 2),
                    (7, 2),
                    (12, 2),
                    (0, 3),
                    (5, 3),
                    (7, 3),
                    (12, 3),
                    (0, 4),
                    (5, 4),
                    (7, 4),
                    (12, 4),
                    (2, 5),
                    (3, 5),
                    (4, 5),
                    (8, 5),
                    (9, 5),
                    (10, 5),
                    (2, 7),
                    (3, 7),
                    (4, 7),
                    (8, 7),
                    (9, 7),
                    (10, 7),
                    (0, 8),
                    (5, 8),
                    (7, 8),
                    (12, 8),
                    (0, 9),
                    (5, 9),
                    (7, 9),
                    (12, 9),
                    (0, 10),
                    (5, 10),
                    (7, 10),
                    (12, 10),
                    (2, 12),
                    (3, 12),
                    (4, 12),
                    (8, 12),
                    (9, 12),
                    (10, 12),
                ]
            ),
        ),
        "gosper_glider_gun": Preset(
            name="gosper_glider_gun",
            # Classic gun, 36x9 bounding box if placed at origin.
            live_cells=tuple(
                (x, y)
                for x, y in [
                    (24, 0),
                    (22, 1),
                    (24, 1),
                    (12, 2),
                    (13, 2),
                    (20, 2),
                    (21, 2),
                    (34, 2),
                    (35, 2),
                    (11, 3),
                    (15, 3),
                    (20, 3),
                    (21, 3),
                    (34, 3),
                    (35, 3),
                    (0, 4),
                    (1, 4),
                    (10, 4),
                    (16, 4),
                    (20, 4),
                    (21, 4),
                    (0, 5),
                    (1, 5),
                    (10, 5),
                    (14, 5),
                    (16, 5),
                    (17, 5),
                    (22, 5),
                    (24, 5),
                    (10, 6),
                    (16, 6),
                    (24, 6),
                    (11, 7),
                    (15, 7),
                    (12, 8),
                    (13, 8),
                ]
            ),
        ),
    }


def list_presets() -> list[Preset]:
    return list(_preset_catalog().values())


def get_preset(name: str) -> Preset | None:
    return _preset_catalog().get(name)


def preset_fits(w: int, h: int, preset: Preset) -> bool:
    if w <= 0 or h <= 0:
        return False
    for x, y in preset.live_cells:
        if x < 0 or y < 0 or x >= w or y >= h:
            return False
    return True


def build_grid_from_preset(
    *,
    w: int,
    h: int,
    preset: Preset,
    device: torch.device,
) -> torch.Tensor:
    grid = torch.zeros((h, w), dtype=torch.uint8, device=device)
    for x, y in preset.live_cells:
        grid[y, x] = 1
    return grid

