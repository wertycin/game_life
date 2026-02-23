# Quickstart: Web Game of Life

**Branch**: `001-life-web-ui`  
**Date**: 2026-02-23

## Goal

Run the app locally (developer workflow) and in a container.

## Local Run (uv)

### Install deps

```bash
uv venv
source .venv/bin/activate
uv pip install -e ".[dev]"
```

### Run the server

Select compute mode at startup (default: `auto`):

```bash
export GAME_LIFE_COMPUTE=auto   # cpu | gpu | auto
uvicorn src.api.app:app --reload --host 0.0.0.0 --port 8000
```

Then open `http://localhost:8000/`.

### Manual smoke steps (zoom/pan/resize)

1. **Preset**: choose `glider` → click “Apply preset” → generation resets to 0 and pattern appears.
2. **Run/Pause**: click “Play” for a few seconds → generation increases; click “Pause” → generation stops.
3. **Speed**: move “Speed” slider to a higher value → steps visibly speed up (within ~1s).
4. **Zoom**: move “Zoom” slider down to ~0.25× and up to ~8× → cells scale accordingly.
5. **Pan**: drag the canvas → view pans smoothly (field moves with drag).
6. **Resize**: set `W`/`H` to smaller values → click “Apply size” → field resizes; out-of-bounds cells are cropped.
7. **Resize while Running**: click “Play”, then apply a new size → simulation auto-pauses and resize applies.
8. **Edit (Paused only)**: while Paused, set “Draw mode” to `toggle` → click/drag on the canvas → cells change.
9. **Edit while Running**: click “Play” → drawing controls are disabled; if you try to apply a preset it is rejected
   with a clear message.

### Run unit tests (unit-only)

```bash
pytest
```

## Container Run (Docker)

### Build

```bash
docker build -t game-life .
```

### Run (CPU default path)

```bash
docker run --rm -p 8000:8000 -e GAME_LIFE_COMPUTE=cpu game-life
```

Open `http://localhost:8000/`.

### Run (auto / GPU requested)

```bash
docker run --rm -p 8000:8000 -e GAME_LIFE_COMPUTE=auto game-life
docker run --rm -p 8000:8000 -e GAME_LIFE_COMPUTE=gpu game-life
```

Notes:
- If `gpu` is requested but unavailable, the backend falls back to CPU and exposes a notice in `/api/state`
  (shown in the UI).
- A GPU-capable container runtime is required to actually use CUDA.

## Dockerfile notes

The current `Dockerfile`:

- Use a slim Python base image.
- Installs dependencies using `uv`.
- Copy only the necessary source files and the single HTML asset.
- Expose a single HTTP port.
- Define a simple entrypoint/command to run the FastAPI application.
- Keep layers and build context small.

## Tests (unit-only)

- CPU tests always run.
- GPU-dependent unit tests, if any, auto-skip when GPU is unavailable.
