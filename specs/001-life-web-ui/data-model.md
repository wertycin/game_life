# Data Model: Web Game of Life

**Branch**: `001-life-web-ui`  
**Date**: 2026-02-23  
**Input**: `spec.md`, `research.md`

## Entities

### Grid

Represents a finite rectangular field.

- **width (W)**: integer > 0
- **height (H)**: integer > 0
- **cells**: set of live cells within bounds, or a dense logical matrix representation

**Invariants**:
- A cell is identified by integer coordinates \((x, y)\) with \(0 \le x < W\), \(0 \le y < H\).
- Out-of-bounds cells are treated as dead.

**Operations**:
- **step()**: apply Game of Life rules to produce next generation.
- **toggle(x, y)**: flip cell state (only when paused).
- **set_alive(x, y)** / **set_dead(x, y)**: used by drawing modes (only when paused).
- **resize(W', H')**: crop to new bounds (keep cells inside; drop cells outside).

### Simulation State

Canonical state managed by the backend.

- **status**: `Paused` | `Running`
- **generation**: integer ≥ 0
- **speed_sps**: integer in [1..60] (steps per second)
- **grid**: current Grid
- **selected_preset**: optional preset name
- **compute_mode_requested**: `cpu` | `gpu` | `auto`
- **compute_mode_effective**: `cpu` | `gpu`
- **last_notice**: optional user-visible message (e.g., GPU requested but not available)

**State transitions**:
- `Paused` → `Running` on Play
- `Running` → `Paused` on Pause
- Resize while `Running` triggers auto-pause before applying resize (per spec FR-020)

### Preset

Named starting configuration.

- **name**: string
- **live_cells**: list/set of \((x, y)\) relative coordinates
- **recommended_min_size**: optional (W, H) guidance

**Rules**:
- Applying a preset to the current Grid is allowed only if all live cells fit within W×H.
- If not fit: application is rejected and a message is surfaced (spec FR-018).

### Viewport (UI-side model)

Viewport exists in the UI layer; the backend does not need to persist it.

- **zoom**: float within [0.25..8]
- **offset_x, offset_y**: pan offsets in screen space (or world space, but canonicalize one)
- **cell_size_px**: derived from zoom

**Operations**:
- screen → cell coordinate mapping (must be stable and unit-testable if implemented as pure functions)

## Notes on Representation

Implementation may choose a dense tensor for `cells` (for torch stepping), but the external model is
defined in terms of W×H + live/dead per coordinate. The internal representation MUST preserve the
finite-boundary semantics and determinism requirements.
