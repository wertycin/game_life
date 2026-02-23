# Quickstart: Web Game of Life

**Branch**: `001-life-web-ui`  
**Date**: 2026-02-23

## Goal

Run the app locally (developer workflow) and in a container.

## Local Run (uv)

High-level steps (implementation will define exact commands):

1. Create/activate an isolated Python environment using `uv`.
2. Install dependencies from `pyproject.toml` lock.
3. Select compute mode via environment variable at startup:
   - `GAME_LIFE_COMPUTE=cpu|gpu|auto` (default: `auto`)
4. Start the FastAPI server.
5. Open the root page in a browser.

## Container Run (Docker)

High-level requirements for the Docker workflow:

- Image is minimal and starts the FastAPI server.
- Compute mode is configured via environment variable.
- CPU mode MUST work out of the box.
- GPU mode is optional and requires a GPU-capable runtime; if GPU is requested but unavailable,
  the app falls back to CPU and surfaces a notice in the UI.

## Minimal Dockerfile (planned characteristics)

The Dockerfile to be implemented later should:

- Use a slim Python base image.
- Install dependencies using `uv` with a locked dependency set.
- Copy only the necessary source files and the single HTML asset.
- Expose a single HTTP port.
- Define a simple entrypoint/command to run the FastAPI application.
- Keep layers and build context small.

## Tests (unit-only)

High-level test commands (implementation will define exact commands):

- Run unit tests via `pytest`.
- CPU tests always run.
- GPU-dependent unit tests, if any, auto-skip when GPU is unavailable.
