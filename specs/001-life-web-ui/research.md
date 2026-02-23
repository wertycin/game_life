# Research: Web Game of Life (torch + FastAPI)

**Branch**: `001-life-web-ui`  
**Date**: 2026-02-23  
**Purpose**: Resolve planning decisions and reduce rework risk before implementation.

## Decisions

### 1) Simulation step math in torch (finite W×H)

**Decision**: Represent the grid as a 2D torch tensor shaped (H, W) with boolean or 0/1 values.
Compute next state using torch operations only. Treat out-of-bounds as dead.

**Rationale**:
- Works on CPU and GPU with the same code paths.
- Deterministic across devices when using the same rules and avoiding nondeterministic ops.

**Alternatives considered**:
- Python loops per cell (too slow, CPU-only bias, violates “all calculations via torch” intent).
- Sparse representations (adds complexity; not needed for initial scope).

### 2) Device selection and fallback

**Decision**: Select compute device once at process startup from an environment variable, with:
- allowed values: `cpu`, `gpu`, `auto`
- behavior:
  - `cpu` → CPU only
  - `gpu` → use GPU if available; otherwise fall back to CPU with a user-visible notice
  - `auto` → prefer GPU if available, else CPU

The exact environment variable name is defined in `quickstart.md` to keep one canonical reference.

**Rationale**:
- Matches the requirement “chosen by environment at app start”.
- Provides predictable behavior and keeps UX simple.

### 3) FastAPI hosting model

**Decision**: Use FastAPI as a single process that:
- serves the single HTML UI page
- exposes a small JSON API for: state read, step, play/pause, speed set, resize W/H, apply preset,
  and cell editing while paused.

**Rationale**:
- Keeps dependencies and deployment simple.
- Enables clean separation: UI draws + sends commands; backend owns canonical simulation state and torch execution.

### 4) “Single HTML” UI strategy

**Decision**: Keep the UI in one `index.html` file, including:
- the minimal markup for controls
- styling for a clean minimalist view
- client-side logic for rendering (canvas), zoom/pan, and input handling

Backend should remain the single source of truth for simulation state.

**Rationale**:
- Aligns with “max UI logic in one HTML file”.
- Avoids building a multi-file frontend toolchain and extra dependencies.

### 5) Minimal dependency policy (runtime)

**Decision**: Keep runtime dependencies to:
- `torch`
- FastAPI and its direct runtime needs
- an ASGI server dependency required to run FastAPI

Avoid adding frontend build tooling; ship static HTML directly.

**Rationale**: Satisfies “minimal dependencies” constitutional constraint.

### 6) Unit-testing-only strategy

**Decision**: Tests remain unit-only and deterministic:
- Simulation rule correctness, determinism (same inputs → same outputs), resize/crop semantics
- Preset “fits” checks and “reject if not fits” rule
- Device selection/fallback logic (GPU tests optional and auto-skipped when unavailable)
- API handler logic may be tested in-process without real network I/O

**Rationale**:
- Aligns with constitution (“unit tests only”, CPU always runnable).
- Catches most regressions without introducing browser or network-driven tests.

## Open Items (Deferred to implementation details)

- Exact set of supported presets and their canonical coordinates (must match the spec and “fits” rule).
- Exact control widgets (slider vs input) as long as UX remains minimal and requirements are met.
