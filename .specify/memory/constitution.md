<!--
Sync Impact Report
- Version change: TEMPLATE → 1.0.0
- Modified principles: placeholder principles → defined (Clean Code, Simple UX/UI, Minimal deps, PyTorch CPU/GPU, Unit tests only)
- Added sections:
  - Additional Constraints (PyTorch CPU/GPU parity, dependency policy)
  - Development Workflow & Quality Gates
- Removed sections: none (template placeholders filled)
- Templates requiring updates:
  - ✅ updated: .specify/templates/plan-template.md
  - ✅ updated: .specify/templates/spec-template.md
  - ✅ updated: .specify/templates/tasks-template.md
  - ⚠ pending: README / runtime docs (not found in repo at time of amendment)
  - N/A: .specify/templates/commands/*.md (directory not present)
- Deferred TODOs: none
-->

# game_life Constitution

## Core Principles

### I. Clean Code (Чистый код)
- Code MUST be readable and maintainable without “tribal knowledge”.
- Names MUST be explicit; functions/classes MUST have a single clear responsibility.
- Complexity MUST be paid down promptly: refactors are part of delivery, not a “later” task.
- “Magic” behavior is forbidden: implicit global state, hidden side effects, and unclear control flow
  MUST be avoided.
- Public APIs MUST be small and stable; internal details MUST stay internal.

### II. Simple UX & UI (Простой UX и UI)
- UX MUST optimize for clarity, predictable behavior, and low cognitive load.
- UI MUST be minimal, consistent, and forgiving: clear defaults, obvious affordances, helpful errors.
- Every user-facing flow MUST have a “happy path” that is short and easy to explain.
- If a design choice increases complexity, it MUST be justified by a concrete user scenario.

### III. Minimal Dependencies (Минимум зависимостей)
- The standard library MUST be preferred whenever feasible.
- New runtime dependencies MUST be added only when they materially reduce complexity or enable
  required functionality; the PR/spec MUST include justification.
- Dependencies MUST be kept up-to-date and minimized: avoid “framework gravity”.
- Optional tooling dependencies (dev-only) are allowed, but MUST not bloat runtime requirements.

### IV. PyTorch + Device Parity (CPU/GPU)
- The project MUST use PyTorch (`torch`) as the ML/compute foundation.
- The codebase MUST support running on both CPU and GPU:
  - Device selection MUST be explicit (`torch.device`) and not hard-coded.
  - GPU usage MUST be optional and guarded (e.g. via `torch.cuda.is_available()`).
  - Model load/save MUST work across devices (use `map_location` where relevant).
- Performance optimizations MUST NOT break correctness or CPU-only execution.

### V. Unit Tests Only (pytest)
- The project MUST use `pytest` for testing.
- Only unit tests are allowed:
  - No integration tests, end-to-end tests, contract tests, UI tests, or networked tests.
  - Unit tests MUST be deterministic and fast.
- Device-related logic MUST be unit-tested:
  - CPU tests MUST always run.
  - GPU tests MAY exist but MUST be skipped automatically when GPU is unavailable.

## Additional Constraints
- **Python**: the project targets modern Python (pin exact version in `pyproject.toml` when known).
- **Dependency policy**:
  - Runtime dependencies MUST be minimal; prefer “one strong dependency” (PyTorch) over many.
  - If a dependency is only for developer experience, it MUST be a dev dependency.
- **Portability**:
  - Features MUST not assume CUDA is present.
  - Default behavior MUST work on CPU without special configuration.

## Development Workflow & Quality Gates
- Every change MUST include appropriate unit tests (or a written justification why a test is not
  applicable).
- PR/review MUST verify:
  - Clean Code principle (readability, naming, cohesion).
  - Minimal Dependencies principle (no unjustified deps).
  - CPU/GPU parity is preserved (no CUDA-only code paths by default).
  - `pytest` passes on CPU.

## Governance
- This constitution supersedes other conventions and templates.
- Amendments MUST be made via PR that updates:
  - `.specify/memory/constitution.md` (this file)
  - any impacted `.specify/templates/*` artifacts
- Versioning follows SemVer:
  - MAJOR: incompatible principle/governance changes
  - MINOR: new principle/section or materially expanded constraints
  - PATCH: clarifications/wording without semantic change
- Compliance is enforced in review: every PR description SHOULD state how it complies with each
  Core Principle (or why an exception is required).

**Version**: 1.0.0 | **Ratified**: 2026-02-23 | **Last Amended**: 2026-02-23
