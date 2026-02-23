from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel

from src.sim.device import select_device_from_env
from src.state.store import ConflictError, Store, StoreError, ValidationError

app = FastAPI(title="Web Game of Life")


def ok_response(*, state: dict) -> dict:
    return {"ok": True, "state": state}


def error_response(*, code: str, message: str, state: dict | None = None) -> dict:
    payload: dict = {"ok": False, "error": {"code": code, "message": message}}
    if state is not None:
        payload["state"] = state
    return payload


_ROOT = Path(__file__).resolve().parents[1]
_INDEX_HTML = _ROOT / "web" / "index.html"

_store = Store(compute=select_device_from_env())


class SpeedRequest(BaseModel):
    speed_sps: int


class PresetRequest(BaseModel):
    name: str


class ResizeRequest(BaseModel):
    w: int
    h: int


class CellEditRequest(BaseModel):
    op: str  # toggle | set_alive | set_dead
    x: int
    y: int


def _store_state() -> dict:
    return _store.read_model()


def _handle_store_error(e: StoreError) -> JSONResponse:
    status = 400
    if isinstance(e, ConflictError):
        status = 409
    elif isinstance(e, ValidationError):
        status = 400
    return JSONResponse(
        status_code=status,
        content=error_response(code=e.code, message=e.message, state=_store_state()),
    )


@app.get("/")
def get_index() -> FileResponse:
    return FileResponse(_INDEX_HTML, media_type="text/html")


@app.get("/api/state", response_model=None)
def get_state():
    return ok_response(state=_store_state())


@app.post("/api/play", response_model=None)
def post_play():
    try:
        _store.play()
        return ok_response(state=_store_state())
    except StoreError as e:
        return _handle_store_error(e)


@app.post("/api/pause", response_model=None)
def post_pause():
    try:
        _store.pause()
        return ok_response(state=_store_state())
    except StoreError as e:
        return _handle_store_error(e)


@app.post("/api/step", response_model=None)
def post_step():
    try:
        if _store.snapshot().status == "Running":
            _store.pause()
        _store.step_once()
        return ok_response(state=_store_state())
    except StoreError as e:
        return _handle_store_error(e)


@app.post("/api/speed", response_model=None)
def post_speed(req: SpeedRequest):
    try:
        _store.set_speed(req.speed_sps)
        return ok_response(state=_store_state())
    except StoreError as e:
        return _handle_store_error(e)


@app.post("/api/preset", response_model=None)
def post_preset(req: PresetRequest):
    try:
        _store.apply_preset(name=req.name)
        return ok_response(state=_store_state())
    except StoreError as e:
        return _handle_store_error(e)


@app.post("/api/resize", response_model=None)
def post_resize(req: ResizeRequest):
    try:
        _store.resize(w=req.w, h=req.h, auto_pause_if_running=True)
        return ok_response(state=_store_state())
    except StoreError as e:
        return _handle_store_error(e)


@app.post("/api/cell", response_model=None)
def post_cell(req: CellEditRequest):
    try:
        op = req.op.strip().lower()
        if op == "toggle":
            _store.toggle_cell(x=req.x, y=req.y)
        elif op in {"set_alive", "alive", "add"}:
            _store.set_cell_alive(x=req.x, y=req.y)
        elif op in {"set_dead", "dead", "remove"}:
            _store.set_cell_dead(x=req.x, y=req.y)
        else:
            raise ValidationError(code="INVALID_OP", message="Unknown cell operation")
        return ok_response(state=_store_state())
    except StoreError as e:
        return _handle_store_error(e)
