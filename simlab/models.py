from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class SimulationKind(str, Enum):
    workflow = "workflow"
    automation = "automation"
    agent = "agent"
    marketplace_skill = "marketplace_skill"
    device_action = "device_action"


class StepType(str, Enum):
    agent = "agent"
    automation = "automation"
    api = "api"
    device = "device"
    skill = "skill"
    decision = "decision"


class FailureMode(str, Enum):
    none = "none"
    timeout = "timeout"
    rate_limit = "rate_limit"
    device_offline = "device_offline"
    bad_response = "bad_response"
    approval_required = "approval_required"


class RiskLevel(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"


class VirtualTarget(BaseModel):
    target_id: str
    name: str
    target_type: str
    provider: str
    capabilities: list[str] = Field(default_factory=list)
    baseline_state: dict[str, Any] = Field(default_factory=dict)


class StepExpectation(BaseModel):
    summary_contains: str | None = None
    status: str = "completed"


class SimulationStep(BaseModel):
    step_id: str
    name: str
    step_type: StepType
    target_id: str | None = None
    action: str
    input_payload: dict[str, Any] = Field(default_factory=dict)
    estimated_cost_usd: float = 0.0
    estimated_duration_ms: int = 250
    risk_level: RiskLevel = RiskLevel.low
    failure_mode: FailureMode = FailureMode.none
    expectation: StepExpectation = Field(default_factory=StepExpectation)


class ScenarioDefinition(BaseModel):
    scenario_id: str
    name: str
    description: str
    kind: SimulationKind
    deterministic_seed: int = 7
    tags: list[str] = Field(default_factory=list)
    steps: list[SimulationStep]


class StepResult(BaseModel):
    step_id: str
    name: str
    status: str
    summary: str
    actual_cost_usd: float
    duration_ms: int
    risk_score: int
    matched_expectation: bool
    tool_used: str
    target_id: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class OutcomeDiff(BaseModel):
    step_id: str
    expected_status: str
    actual_status: str
    expected_summary_contains: str | None = None
    actual_summary: str
    matched: bool


class SimulationRun(BaseModel):
    run_id: str
    scenario_id: str
    scenario_name: str
    kind: SimulationKind
    started_at: datetime
    completed_at: datetime
    total_cost_usd: float
    total_duration_ms: int
    overall_risk_score: int
    status: str
    results: list[StepResult]
    diffs: list[OutcomeDiff]


class ScenarioCreateRequest(BaseModel):
    name: str
    description: str
    kind: SimulationKind
    tags: list[str] = Field(default_factory=list)
    steps: list[SimulationStep]


class RunRequest(BaseModel):
    scenario_id: str


class CompareRequest(BaseModel):
    expected_run_id: str
    actual_run_id: str


def utc_now() -> datetime:
    return datetime.now(timezone.utc)
