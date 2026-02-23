# Implementation Plan: Web Game of Life

**Branch**: `001-life-web-ui` | **Date**: 2026-02-23 | **Spec**: `specs/001-life-web-ui/spec.md`
**Input**: Feature specification from `specs/001-life-web-ui/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/plan-template.md` for the execution workflow.

## Summary

Single-page web “Game of Life” with a minimalist UI (grid + controls) and zoom/pan navigation.
Simulation is computed via `torch` on CPU or GPU (selected by environment at application start).
Backend serves the UI and exposes a small in-process HTTP API for stepping, running/pausing,
editing cells, resizing the finite W×H field, and applying presets.

## Technical Context

<!--
  ACTION REQUIRED: Replace the content in this section with the technical details
  for the project. The structure here is presented in advisory capacity to guide
  the iteration process.
-->

**Language/Version**: Python 3.12  
**Primary Dependencies**: FastAPI (web server), `torch` (all simulation math), ASGI server dependency (for running FastAPI)  
**Storage**: N/A (in-memory simulation state)  
**Testing**: `pytest` unit tests only (no integration/e2e/contract/UI tests)  
**Target Platform**: Local dev on macOS + containerized run on Linux  
**Project Type**: Minimal web service serving a single HTML page + JSON API  
**Performance Goals**: Smooth UI interaction; simulation step latency fast enough for 1–60 steps/sec at typical grid sizes  
**Constraints**: Minimal runtime deps; CPU/GPU parity; finite field W×H; UI logic consolidated into one HTML file as much as practical  
**Scale/Scope**: Single user, single session, single page

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- **Clean Code**: Plan keeps small, cohesive modules (simulation core, state management, API layer, UI page).
- **Simple UX/UI**: One page, minimal controls, predictable states (Running/Paused) and clear error messages.
- **Minimal Dependencies**: Keep runtime deps to `torch` + minimal web stack.
- **PyTorch + CPU/GPU parity**: Device chosen at startup; explicit device handling; CPU always supported.
- **Unit tests only**: Tests cover simulation stepping, resize/crop semantics, preset fitting, device selection/fallback,
  and viewport math where implemented outside the browser.

*GATE RESULT (pre-research)*: PASS (no principle violations introduced by the plan).

## Project Structure

### Documentation (this feature)

```text
specs/[###-feature]/
├── plan.md              # This file (/speckit.plan command output)
├── research.md          # Phase 0 output (/speckit.plan command)
├── data-model.md        # Phase 1 output (/speckit.plan command)
├── quickstart.md        # Phase 1 output (/speckit.plan command)
├── contracts/           # Phase 1 output (/speckit.plan command)
└── tasks.md             # Phase 2 output (/speckit.tasks command - NOT created by /speckit.plan)
```

### Source Code (repository root)
<!--
  ACTION REQUIRED: Replace the placeholder tree below with the concrete layout
  for this feature. Delete unused options and expand the chosen structure with
  real paths (e.g., apps/admin, packages/something). The delivered plan must
  not include Option labels.
-->

```text
src/
├── web/
│   └── index.html        # single-page UI (as much logic as practical here)
├── sim/
│   ├── engine.py         # torch-based step function + rules
│   └── presets.py        # preset definitions and fit checks
├── state/
│   └── store.py          # in-memory simulation state + resize/crop semantics
└── api/
    └── app.py            # FastAPI app: serve UI + JSON endpoints

tests/
└── unit/
    ├── test_engine.py
    ├── test_store.py
    └── test_presets.py

pyproject.toml            # uv-managed deps and project metadata
Dockerfile                # minimal runtime container (planned; implemented later)
```

**Structure Decision**: Single backend project serving one HTML file (`src/web/index.html`) plus a small
Python codebase (`src/*`) and `tests/unit/*`.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| N/A | No constitution gates are violated by the intended architecture | N/A |

## Phase 0: Outline & Research (deliverable: `research.md`)

**Goal**: Lock down implementation choices driven by constraints:
torch-only simulation math, CPU/GPU parity, FastAPI hosting, “single HTML” UI strategy,
and unit-tests-only discipline.

Research questions to resolve (and record as decisions):
- Torch implementation approach for finite W×H Game of Life (padding/neighbor counting strategy).
- Device selection contract (env var naming, allowed values, fallback behavior).
- FastAPI shape for serving a single HTML file + JSON endpoints (no external persistence).
- Minimal dependency set compatible with FastAPI and the above constraints.
- Containerization approach: minimal image and runtime env vars.
- Unit test strategy that stays unit-only while still validating request handling and core logic.

## Phase 1: Design & Contracts (deliverables: `data-model.md`, `contracts/`, `quickstart.md`)

**Goal**: Convert the spec into concrete internal models and external interface contracts.

- **Data model**: define simulation state, grid representation, presets, viewport math boundaries.
- **Contracts**: define the JSON API the HTML UI uses to drive the simulation.
- **Quickstart**: document how to run locally (uv) and in container, including CPU/GPU mode selection.

## Phase 1: Constitution Re-check (post-design)

Re-check gates after design artifacts exist:
- No additional runtime deps beyond the minimal set.
- API remains small and explicit; no hidden side effects.
- CPU default works; GPU optional, with clear fallback semantics.
- Tests remain unit-only; no browser-driven or networked tests.

## Phase 2: Planning Stop Condition

This `/speckit.plan` output stops after producing planning artifacts (no implementation code).
