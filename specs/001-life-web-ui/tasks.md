---

description: "Task list for Web Game of Life implementation"
---

# Tasks: Web Game of Life

**Input**: Design documents from `/specs/001-life-web-ui/`
**Prerequisites**: plan.md (required), spec.md (required), research.md, data-model.md, contracts/

**Tests**: Unit tests with `pytest` are REQUIRED by the constitution (no integration/e2e/contract/UI tests).

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure (uv, FastAPI, torch, unit testing)

- [x] T001 Create source/test directories per plan in `src/` and `tests/unit/`
- [x] T002 Initialize `pyproject.toml` for uv-managed dependencies and project metadata
- [x] T003 Add runtime dependencies (FastAPI, torch, ASGI server) to `pyproject.toml`
- [x] T004 Add dev dependencies (`pytest`, minimal formatter/linter if desired) to `pyproject.toml`
- [x] T005 [P] Create `src/api/app.py` entrypoint placeholder (no business logic yet)
- [x] T006 [P] Create `src/web/index.html` placeholder with minimal layout (no behavior yet)
- [x] T007 [P] Create `tests/unit/` scaffolding (`tests/unit/test_engine.py`, `tests/unit/test_store.py`, `tests/unit/test_presets.py`)
- [x] T008 Document local run + test commands in `specs/001-life-web-ui/quickstart.md` (keep aligned with implementation)

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core domain + state management required for ALL user stories

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [x] T009 Define canonical in-memory state model and invariants in `src/state/store.py` (Paused/Running, generation, speed_sps, grid W×H)
- [x] T010 Define finite field semantics and resize/crop behavior in `src/state/store.py` (spec FR-017/FR-019/FR-020)
- [x] T011 Implement environment-driven compute mode selection + fallback in `src/sim/device.py` (from `research.md`)
- [x] T012 Implement preset catalog + “fits W×H” rule in `src/sim/presets.py` (spec FR-005/FR-018)
- [x] T013 Implement torch-only simulation step function in `src/sim/engine.py` (finite W×H; out-of-bounds dead)
- [x] T014 Wire state store to engine/device/presets in `src/state/store.py` (single API surface for backend)
- [x] T015 Define minimal error model (codes + user message) for API in `src/api/app.py` (align `contracts/http-api.md`)
- [x] T016 Ensure store enforces “no edits while Running” in `src/state/store.py` (spec FR-015)

**Checkpoint**: Foundation ready — user story implementation can now begin

---

## Phase 3: User Story 1 - Run Simulation (Priority: P1) 🎯 MVP

**Goal**: One-page UI can load a preset, play/pause, step, set speed, and show generation + notices.

**Independent Test**: Unit tests cover step correctness, generation increments, speed bounds, preset apply rules,
and CPU/GPU selection/fallback determinism (without browser or network).

### Unit Tests for User Story 1 (REQUIRED) ⚠️

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [x] T017 [P] [US1] Unit test for Game of Life step rules on known patterns in `tests/unit/test_engine.py`
- [x] T018 [P] [US1] Unit test for determinism across CPU-only runs in `tests/unit/test_engine.py`
- [x] T019 [P] [US1] Unit test for speed bounds (1..60) in `tests/unit/test_store.py`
- [x] T020 [P] [US1] Unit test for applying preset resets generation and sets grid in `tests/unit/test_presets.py`
- [x] T021 [P] [US1] Unit test: preset that doesn’t fit W×H is rejected with message and no state change in `tests/unit/test_presets.py`
- [x] T022 [P] [US1] Unit test for compute mode selection and GPU→CPU fallback behavior in `tests/unit/test_engine.py`

### Implementation for User Story 1

- [x] T023 [US1] Implement `GET /` to serve `src/web/index.html` in `src/api/app.py`
- [x] T024 [US1] Implement `GET /api/state` read model in `src/api/app.py` (align `contracts/http-api.md`)
- [x] T025 [US1] Implement `POST /api/play` + `POST /api/pause` in `src/api/app.py`
- [x] T026 [US1] Implement `POST /api/step` with chosen semantics (auto-pause then step if Running) in `src/api/app.py`
- [x] T027 [US1] Implement `POST /api/speed` validation + apply in `src/api/app.py`
- [x] T028 [US1] Implement `POST /api/preset` with “fits” check and user-visible error on reject in `src/api/app.py`
- [x] T029 [US1] Implement minimal UI controls + state display in `src/web/index.html` (play/pause/step, speed, preset, generation, notice)
- [x] T030 [US1] Implement UI polling/refresh strategy in `src/web/index.html` (simple and deterministic)
- [x] T031 [US1] Implement run-loop timing based on speed_sps in `src/web/index.html` (1–60 steps/sec)

**Checkpoint**: MVP — User Story 1 works end-to-end and is independently testable via unit tests

---

## Phase 4: User Story 2 - Navigate Field (Zoom/Pan) (Priority: P2)

**Goal**: User can zoom (0.25×–8×) and pan the finite W×H field in a minimalist way.

**Independent Test**: Server-side logic remains unit-tested; UI zoom/pan interactions are validated via
manual smoke steps documented in `quickstart.md` (no UI/e2e tests per constitution).

### Unit Tests for User Story 2 (REQUIRED) ⚠️

- [x] T032 [P] [US2] Unit test: state read model includes stable grid dimensions W×H for renderer in `tests/unit/test_store.py`
- [x] T033 [P] [US2] Unit test: resize operation crops correctly and preserves in-bounds cells in `tests/unit/test_store.py`

### Implementation for User Story 2

- [x] T034 [US2] Implement canvas-based grid rendering with zoom in `src/web/index.html` (range 0.25×–8×)
- [x] T035 [US2] Implement pan (drag) interaction in `src/web/index.html`
- [x] T036 [US2] Implement UI control to edit W and H values in `src/web/index.html`
- [x] T037 [US2] Implement `POST /api/resize` in `src/api/app.py` with auto-pause if Running (spec FR-020)
- [x] T038 [US2] Add manual smoke steps for zoom/pan/resize to `specs/001-life-web-ui/quickstart.md`

**Checkpoint**: User can navigate the field and resize it; resizing is consistent with cropping rules

---

## Phase 5: User Story 3 - Edit Initial State (Draw/Toggle Cells) (Priority: P3)

**Goal**: While paused, user can toggle cells and use drawing modes (add/remove/toggle) to build an initial state.

**Independent Test**: Unit tests validate store edit operations, bounds checks, and rejection while Running.

### Unit Tests for User Story 3 (REQUIRED) ⚠️

- [x] T039 [P] [US3] Unit test: toggle/set-alive/set-dead operations update grid correctly in `tests/unit/test_store.py`
- [x] T040 [P] [US3] Unit test: out-of-bounds edits are rejected (validation) in `tests/unit/test_store.py`
- [x] T041 [P] [US3] Unit test: edits while Running are rejected (FR-015) in `tests/unit/test_store.py`

### Implementation for User Story 3

- [x] T042 [US3] Implement `POST /api/cell` edit endpoint in `src/api/app.py` (toggle / set-alive / set-dead)
- [x] T043 [US3] Implement paused-only enforcement + clear error message mapping in `src/api/app.py`
- [x] T044 [US3] Implement click-to-toggle behavior in `src/web/index.html` (maps click → cell coordinate)
- [x] T045 [US3] Implement draw mode selector (add/remove/toggle) in `src/web/index.html`
- [x] T046 [US3] Implement drag-to-draw gesture in `src/web/index.html` (applies chosen draw mode)

**Checkpoint**: User can build a custom initial state while paused and run it via US1 controls

---

## Phase 6: Packaging & Deployment (Docker + uv)

**Purpose**: Minimal, correct containerization and repeatable dependency installation

- [x] T047 Create minimal `Dockerfile` aligned with `specs/001-life-web-ui/quickstart.md`
- [x] T048 Ensure container supports compute mode env var contract (cpu/gpu/auto) and CPU default path in `Dockerfile` and `src/sim/device.py`
- [x] T049 Add a short “container run” section to `specs/001-life-web-ui/quickstart.md` matching the Dockerfile

---

## Phase N: Polish & Cross-Cutting Concerns

**Purpose**: Cleanup, consistency, and guardrails

- [x] T050 [P] Tighten error messages and notices for rejected actions (preset too big, edit while running, OOB edit) in `src/api/app.py`
- [x] T051 [P] Add additional unit tests for edge cases (resize while running triggers pause; preset apply while running semantics) in `tests/unit/test_store.py`
- [x] T052 Ensure dependency set stays minimal; remove unused deps from `pyproject.toml` and `Dockerfile`
- [x] T053 Run and update `specs/001-life-web-ui/quickstart.md` smoke steps to match final UX

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — start immediately
- **Foundational (Phase 2)**: Depends on Setup — BLOCKS all user stories
- **US1 (Phase 3)**: Depends on Foundational — MVP
- **US2 (Phase 4)**: Depends on US1 + resize endpoint
- **US3 (Phase 5)**: Depends on US1 + cell editing endpoint
- **Packaging (Phase 6)**: Can be started after Phase 1, but finalize after US1 to confirm runtime behavior
- **Polish (Final)**: After desired stories complete

### Parallel Opportunities

- Most unit test tasks are [P] and can run in parallel per file
- UI work in `src/web/index.html` can proceed in parallel with API wiring once foundation is stable

## Parallel Example: User Story 1

```bash
# Unit tests
Task: "Write pattern step tests in tests/unit/test_engine.py"
Task: "Write preset fit/reject tests in tests/unit/test_presets.py"
Task: "Write speed bounds tests in tests/unit/test_store.py"

# API endpoints
Task: "Implement /api/state + /api/play + /api/pause in src/api/app.py"
Task: "Implement /api/step + /api/speed + /api/preset in src/api/app.py"

# UI
Task: "Implement controls + render loop in src/web/index.html"
```

