from __future__ import annotations

from dataclasses import dataclass

import torch

from src.sim.device import DeviceSelection
from src.sim.engine import step_grid
from src.sim.presets import Preset, build_grid_from_preset, get_preset, preset_fits


class StoreError(Exception):
    code: str
    message: str

    def __init__(self, *, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


class ValidationError(StoreError):
    pass


class ConflictError(StoreError):
    pass


@dataclass
class SimulationState:
    status: str  # Paused | Running
    generation: int
    speed_sps: int
    w: int
    h: int
    grid: torch.Tensor  # uint8 (H, W) on selected device
    compute: DeviceSelection
    selected_preset: str | None = None
    notice: str | None = None


def _grid_to_cells(grid: torch.Tensor) -> list[list[int]]:
    if grid.numel() == 0:
        return []
    nz = torch.nonzero(grid.to(dtype=torch.uint8), as_tuple=False)
    if nz.numel() == 0:
        return []
    coords = [(int(x), int(y)) for y, x in nz.tolist()]
    coords.sort(key=lambda t: (t[1], t[0]))
    return [[x, y] for x, y in coords]


class Store:
    def __init__(self, *, compute: DeviceSelection, w: int = 64, h: int = 48, speed_sps: int = 10):
        if w <= 0 or h <= 0:
            raise ValueError("w and h must be > 0")
        self._compute = compute
        self._status: str = "Paused"
        self._generation: int = 0
        self._speed_sps: int = 10
        self._w = int(w)
        self._h = int(h)
        self._grid = torch.zeros((self._h, self._w), dtype=torch.uint8, device=self._compute.device)
        self._selected_preset: str | None = None
        self._notice: str | None = compute.notice
        self.set_speed(speed_sps)

    def snapshot(self) -> SimulationState:
        return SimulationState(
            status=self._status,
            generation=self._generation,
            speed_sps=self._speed_sps,
            w=self._w,
            h=self._h,
            grid=self._grid,
            compute=self._compute,
            selected_preset=self._selected_preset,
            notice=self._notice,
        )

    def read_model(self) -> dict:
        s = self.snapshot()
        return {
            "status": s.status,
            "generation": s.generation,
            "speed_sps": s.speed_sps,
            "grid": {"w": s.w, "h": s.h, "cells": _grid_to_cells(s.grid)},
            "compute_mode_effective": s.compute.effective,
            "notice": s.notice,
        }

    def play(self) -> None:
        self._status = "Running"

    def pause(self) -> None:
        self._status = "Paused"

    def set_speed(self, speed_sps: int) -> None:
        try:
            speed_sps_int = int(speed_sps)
        except Exception as e:  # noqa: BLE001
            raise ValidationError(code="INVALID_SPEED", message="Speed must be an integer") from e

        if speed_sps_int < 1 or speed_sps_int > 60:
            raise ValidationError(code="INVALID_SPEED", message="Speed must be in range 1..60")
        self._speed_sps = speed_sps_int

    def step_once(self) -> None:
        self._grid = step_grid(self._grid)
        self._generation += 1

    def resize(self, *, w: int, h: int, auto_pause_if_running: bool = True) -> None:
        w = int(w)
        h = int(h)
        if w <= 0 or h <= 0:
            raise ValidationError(code="INVALID_SIZE", message="W and H must be positive integers")

        if auto_pause_if_running and self._status == "Running":
            self._status = "Paused"

        old = self._grid
        new = torch.zeros((h, w), dtype=torch.uint8, device=self._compute.device)
        copy_h = min(int(old.shape[0]), h)
        copy_w = min(int(old.shape[1]), w)
        if copy_h > 0 and copy_w > 0:
            new[0:copy_h, 0:copy_w] = old[0:copy_h, 0:copy_w]

        self._grid = new
        self._w = w
        self._h = h

    def apply_preset(self, *, name: str) -> None:
        if self._status == "Running":
            raise ConflictError(
                code="RUNNING",
                message="Cannot apply a preset while Running. Pause the simulation first.",
            )

        preset = get_preset(name)
        if preset is None:
            raise ValidationError(code="UNKNOWN_PRESET", message="Unknown preset name")
        if not preset_fits(self._w, self._h, preset):
            raise ValidationError(
                code="PRESET_DOES_NOT_FIT",
                message="Preset does not fit current field size. Increase W/H or choose another preset.",
            )

        self._grid = build_grid_from_preset(w=self._w, h=self._h, preset=preset, device=self._compute.device)
        self._generation = 0
        self._selected_preset = preset.name

    def _require_paused_for_edit(self) -> None:
        if self._status == "Running":
            raise ConflictError(
                code="RUNNING",
                message="Cannot edit the field while Running. Pause the simulation first.",
            )

    def _require_in_bounds(self, *, x: int, y: int) -> None:
        if x < 0 or y < 0 or x >= self._w or y >= self._h:
            raise ValidationError(
                code="OUT_OF_BOUNDS",
                message="Cell coordinates out of bounds for the current field size",
            )

    def toggle_cell(self, *, x: int, y: int) -> None:
        self._require_paused_for_edit()
        x = int(x)
        y = int(y)
        self._require_in_bounds(x=x, y=y)
        self._grid[y, x] = 0 if int(self._grid[y, x].item()) == 1 else 1

    def set_cell_alive(self, *, x: int, y: int) -> None:
        self._require_paused_for_edit()
        x = int(x)
        y = int(y)
        self._require_in_bounds(x=x, y=y)
        self._grid[y, x] = 1

    def set_cell_dead(self, *, x: int, y: int) -> None:
        self._require_paused_for_edit()
        x = int(x)
        y = int(y)
        self._require_in_bounds(x=x, y=y)
        self._grid[y, x] = 0

