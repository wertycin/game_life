from __future__ import annotations

from dataclasses import dataclass
import os

import torch


@dataclass(frozen=True)
class DeviceSelection:
    requested: str  # cpu | gpu | auto
    effective: str  # cpu | gpu
    device: torch.device
    notice: str | None = None


def select_device_from_env(env: dict[str, str] | None = None) -> DeviceSelection:
    env = os.environ if env is None else env

    raw = (env.get("GAME_LIFE_COMPUTE") or "auto").strip().lower()
    requested = raw if raw in {"cpu", "gpu", "auto"} else "auto"
    if raw not in {"cpu", "gpu", "auto"}:
        notice = f"Unknown compute mode '{raw}', using auto"
    else:
        notice = None

    has_gpu = bool(torch.cuda.is_available())
    if requested == "cpu":
        return DeviceSelection(requested="cpu", effective="cpu", device=torch.device("cpu"), notice=notice)

    if requested == "gpu":
        if has_gpu:
            return DeviceSelection(
                requested="gpu",
                effective="gpu",
                device=torch.device("cuda"),
                notice=notice,
            )
        fallback_notice = "GPU requested but unavailable, using CPU"
        combined = fallback_notice if notice is None else f"{notice}; {fallback_notice}"
        return DeviceSelection(requested="gpu", effective="cpu", device=torch.device("cpu"), notice=combined)

    # auto
    if has_gpu:
        return DeviceSelection(requested="auto", effective="gpu", device=torch.device("cuda"), notice=notice)
    return DeviceSelection(requested="auto", effective="cpu", device=torch.device("cpu"), notice=notice)

