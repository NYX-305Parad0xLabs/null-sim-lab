from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

from simlab.engine.store import store
from simlab.models import CompareRequest, RunRequest, ScenarioCreateRequest

BASE_DIR = Path(__file__).resolve().parents[1]
STATIC_DIR = BASE_DIR / "web" / "static"

app = FastAPI(title="null-sim-lab", version="0.1.0")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/", response_class=HTMLResponse)
def index() -> str:
    return (STATIC_DIR / "index.html").read_text(encoding="utf-8")


@app.get("/api/scenarios")
def list_scenarios():
    return {"items": store.scenarios()}


@app.get("/api/scenarios/{scenario_id}")
def get_scenario(scenario_id: str):
    try:
        return store.scenario(scenario_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="scenario not found") from exc


@app.post("/api/scenarios")
def create_scenario(request: ScenarioCreateRequest):
    return store.create_scenario(request)


@app.get("/api/targets")
def list_targets():
    return {"items": store.virtual_targets()}


@app.get("/api/runs")
def list_runs():
    return {"items": store.runs()}


@app.post("/api/runs")
def run_scenario(request: RunRequest):
    try:
        return store.run(request.scenario_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="scenario not found") from exc


@app.post("/api/compare")
def compare_runs(request: CompareRequest):
    try:
        return {"items": store.compare(request)}
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="run not found") from exc
