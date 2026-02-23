# Contracts: HTTP API (UI ↔ Backend)

**Branch**: `001-life-web-ui`  
**Date**: 2026-02-23  
**Purpose**: Define the minimal JSON interface used by the single-page UI.

## Principles

- All operations are in-process HTTP calls (no external services).
- Responses are JSON.
- Errors are user-actionable and map to simple UI messages.
- The backend is the source of truth for simulation state.

## Resources

### Simulation State (read model)

**Fields** (minimum):
- `status`: `"Paused"` | `"Running"`
- `generation`: integer
- `speed_sps`: integer (1..60)
- `grid`: includes `w`, `h`, and a representation of live cells (coordinate list is acceptable)
- `compute_mode_effective`: `"cpu"` | `"gpu"`
- `notice`: optional string (e.g., “GPU requested but unavailable, using CPU”)

## Endpoints (minimal set)

### `GET /`

Serves the single HTML page.

### `GET /api/state`

Returns the current Simulation State read model.

### `POST /api/play`

Transitions to `Running`.

### `POST /api/pause`

Transitions to `Paused`.

### `POST /api/step`

Applies exactly one simulation step (generation +1). If currently `Running`, the server MAY either:
- reject the request, or
- auto-pause then step

Pick one and keep it consistent across UI and tests (default recommendation: auto-pause then step).

### `POST /api/speed`

Sets `speed_sps` within [1..60].

### `POST /api/resize`

Sets field size to W×H.

Rules:
- If state is `Running`, server auto-pauses before applying resize (spec FR-020).
- Cells outside the new bounds are dropped (spec FR-019).

### `POST /api/preset`

Applies a named preset.

Rules:
- Only allowed when paused (or auto-pause first, if we choose to support it).
- If preset does not fit current W×H: reject, keep state unchanged, return a user-visible message
  (spec FR-018; acceptance scenario in User Story 1).

### `POST /api/cell`

Edits cells while paused.

Operations (one of):
- toggle a single cell
- set-alive / set-dead (for drawing modes)

Rules:
- While `Running`, requests are rejected (spec FR-015).
- Coordinates must be within bounds; out-of-bounds edits are rejected as validation errors.

## Error Contract (common)

On rejection, responses include:
- machine-readable error code (small stable set)
- human-readable message suitable for showing in the UI
