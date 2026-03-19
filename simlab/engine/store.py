from __future__ import annotations

import json
from collections import deque
from pathlib import Path

from simlab.engine.simulator import SimulationEngine
from simlab.models import (
    CompareRequest,
    ScenarioCreateRequest,
    ScenarioDefinition,
    SimulationRun,
    SimulationStep,
    SimulationKind,
    StepExpectation,
    StepType,
    FailureMode,
    RiskLevel,
    VirtualTarget,
)


class SimulationStore:
    def __init__(self) -> None:
        self._targets = self._seed_targets()
        self._engine = SimulationEngine(self._targets)
        self._scenarios = self._load_seed_scenarios()
        self.reset_runtime_state()

    def virtual_targets(self) -> list[VirtualTarget]:
        return [target.model_copy(deep=True) for target in self._targets]

    def scenarios(self) -> list[ScenarioDefinition]:
        return [item.model_copy(deep=True) for item in self._scenarios.values()]

    def scenario(self, scenario_id: str) -> ScenarioDefinition:
        return self._scenarios[scenario_id].model_copy(deep=True)

    def create_scenario(self, request: ScenarioCreateRequest) -> ScenarioDefinition:
        scenario_id = f"scenario-{len(self._scenarios) + 1:03d}"
        scenario = self._engine.create_scenario(scenario_id, request)
        self._scenarios[scenario_id] = scenario
        return scenario.model_copy(deep=True)

    def run(self, scenario_id: str) -> SimulationRun:
        scenario = self._scenarios[scenario_id]
        run_id = f"run-{len(self._runs) + 1:04d}"
        run = self._engine.run(run_id, scenario)
        self._runs.appendleft(run)
        return run.model_copy(deep=True)

    def runs(self) -> list[SimulationRun]:
        return [item.model_copy(deep=True) for item in self._runs]

    def compare(self, request: CompareRequest):
        runs = {item.run_id: item for item in self._runs}
        return self._engine.compare_runs(runs[request.expected_run_id], runs[request.actual_run_id])

    def reset_runtime_state(self) -> None:
        self._runs: deque[SimulationRun] = deque(maxlen=100)

    def _load_seed_scenarios(self) -> dict[str, ScenarioDefinition]:
        seed_dir = Path(__file__).resolve().parents[2] / "scenarios"
        scenarios: dict[str, ScenarioDefinition] = {}
        for path in sorted(seed_dir.glob("*.json")):
            data = json.loads(path.read_text(encoding="utf-8"))
            scenario = ScenarioDefinition.model_validate(data)
            scenarios[scenario.scenario_id] = scenario
        return scenarios

    def _seed_targets(self) -> list[VirtualTarget]:
        return [
            VirtualTarget(
                target_id="vdev-light-01",
                name="Virtual Studio Light",
                target_type="smart_light",
                provider="sim-bridge",
                capabilities=["power.toggle", "light.set_brightness"],
                baseline_state={"power": True, "brightness": 60},
            ),
            VirtualTarget(
                target_id="vdev-camera-01",
                name="Virtual Entry Camera",
                target_type="camera",
                provider="sim-bridge",
                capabilities=["camera.snapshot", "camera.enable_stream"],
                baseline_state={"stream_enabled": False},
            ),
            VirtualTarget(
                target_id="vapi-market-01",
                name="Marketplace Sandbox API",
                target_type="api",
                provider="sim-http",
                capabilities=["POST /install", "GET /skills"],
                baseline_state={"latency_ms": 120},
            ),
        ]


store = SimulationStore()
