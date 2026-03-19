from __future__ import annotations

from dataclasses import dataclass
from random import Random
from typing import Any

from simlab.models import (
    FailureMode,
    OutcomeDiff,
    RiskLevel,
    ScenarioDefinition,
    ScenarioCreateRequest,
    SimulationRun,
    StepResult,
    VirtualTarget,
    utc_now,
)


def risk_value(level: RiskLevel) -> int:
    return {
        RiskLevel.low: 20,
        RiskLevel.medium: 55,
        RiskLevel.high: 85,
    }[level]


@dataclass
class ExecutionContext:
    randomizer: Random
    targets: dict[str, VirtualTarget]


class SimulationEngine:
    def __init__(self, targets: list[VirtualTarget]) -> None:
        self._targets = {target.target_id: target for target in targets}

    def create_scenario(self, scenario_id: str, request: ScenarioCreateRequest) -> ScenarioDefinition:
        return ScenarioDefinition(
            scenario_id=scenario_id,
            name=request.name,
            description=request.description,
            kind=request.kind,
            tags=request.tags,
            steps=request.steps,
        )

    def run(self, run_id: str, scenario: ScenarioDefinition) -> SimulationRun:
        started_at = utc_now()
        context = ExecutionContext(randomizer=Random(scenario.deterministic_seed), targets=self._targets)
        results: list[StepResult] = []
        diffs: list[OutcomeDiff] = []

        for step in scenario.steps:
            target = context.targets.get(step.target_id) if step.target_id else None
            summary, status, metadata = self._simulate_step(step.action, step.input_payload, target, step.failure_mode)
            if step.failure_mode == FailureMode.none:
                duration_ms = step.estimated_duration_ms + context.randomizer.randint(0, 15)
            else:
                duration_ms = step.estimated_duration_ms + context.randomizer.randint(30, 90)
            actual_cost = round(step.estimated_cost_usd * (1.0 if status == "completed" else 0.35), 4)
            matched = status == step.expectation.status and (
                step.expectation.summary_contains is None or step.expectation.summary_contains.lower() in summary.lower()
            )
            result = StepResult(
                step_id=step.step_id,
                name=step.name,
                status=status,
                summary=summary,
                actual_cost_usd=actual_cost,
                duration_ms=duration_ms,
                risk_score=risk_value(step.risk_level),
                matched_expectation=matched,
                tool_used=self._tool_name(step.action, target),
                target_id=step.target_id,
                metadata=metadata,
            )
            diff = OutcomeDiff(
                step_id=step.step_id,
                expected_status=step.expectation.status,
                actual_status=status,
                expected_summary_contains=step.expectation.summary_contains,
                actual_summary=summary,
                matched=matched,
            )
            results.append(result)
            diffs.append(diff)

        completed_at = utc_now()
        total_cost = round(sum(item.actual_cost_usd for item in results), 4)
        total_duration = sum(item.duration_ms for item in results)
        overall_risk = round(sum(item.risk_score for item in results) / max(len(results), 1))
        status = "completed" if all(item.status == "completed" for item in results) else "attention_required"
        return SimulationRun(
            run_id=run_id,
            scenario_id=scenario.scenario_id,
            scenario_name=scenario.name,
            kind=scenario.kind,
            started_at=started_at,
            completed_at=completed_at,
            total_cost_usd=total_cost,
            total_duration_ms=total_duration,
            overall_risk_score=overall_risk,
            status=status,
            results=results,
            diffs=diffs,
        )

    def compare_runs(self, expected: SimulationRun, actual: SimulationRun) -> list[OutcomeDiff]:
        expected_map = {item.step_id: item for item in expected.results}
        diffs: list[OutcomeDiff] = []
        for item in actual.results:
            prior = expected_map.get(item.step_id)
            if prior is None:
                diffs.append(
                    OutcomeDiff(
                        step_id=item.step_id,
                        expected_status="missing",
                        actual_status=item.status,
                        actual_summary=item.summary,
                        matched=False,
                    )
                )
                continue
            matched = prior.status == item.status and prior.summary == item.summary
            diffs.append(
                OutcomeDiff(
                    step_id=item.step_id,
                    expected_status=prior.status,
                    actual_status=item.status,
                    actual_summary=item.summary,
                    expected_summary_contains=prior.summary,
                    matched=matched,
                )
            )
        return diffs

    def _simulate_step(
        self,
        action: str,
        payload: dict[str, Any],
        target: VirtualTarget | None,
        failure_mode: FailureMode,
    ) -> tuple[str, str, dict[str, Any]]:
        if failure_mode == FailureMode.timeout:
            return "Timed out while waiting for response.", "failed", {"failure_mode": failure_mode}
        if failure_mode == FailureMode.rate_limit:
            return "Rate limit encountered from simulated API.", "failed", {"failure_mode": failure_mode}
        if failure_mode == FailureMode.device_offline:
            return "Target device is offline in the simulation.", "failed", {"failure_mode": failure_mode}
        if failure_mode == FailureMode.bad_response:
            return "Received malformed response from the fake provider.", "failed", {"failure_mode": failure_mode}
        if failure_mode == FailureMode.approval_required:
            return "Action blocked pending human approval.", "blocked", {"failure_mode": failure_mode}

        if action == "agent.research":
            topic = payload.get("topic", "topic")
            return f"Agent produced a research brief for {topic}.", "completed", {"artifact": "research-brief.md"}
        if action == "automation.trigger":
            return "Automation completed its simulated trigger path.", "completed", {"jobs": 1}
        if action == "api.post":
            endpoint = payload.get("endpoint", "/")
            return f"Fake API accepted POST to {endpoint}.", "completed", {"status_code": 200}
        if action == "skill.install":
            skill = payload.get("skill_name", "skill")
            return f"Marketplace skill {skill} installed into sandbox.", "completed", {"installed": True}
        if action == "device.command":
            name = target.name if target else "device"
            capability = payload.get("capability", "unknown")
            return f"Virtual device {name} executed {capability}.", "completed", {"state": payload}
        if action == "decision.branch":
            branch = payload.get("branch", "default")
            return f"Decision engine selected {branch} branch.", "completed", {"branch": branch}
        return "Simulation step completed with a generic handler.", "completed", {}

    def _tool_name(self, action: str, target: VirtualTarget | None) -> str:
        if action == "device.command" and target:
            return f"{target.provider}:{target.target_type}"
        if action == "api.post":
            return "fake-api"
        if action == "skill.install":
            return "marketplace-installer"
        if action == "agent.research":
            return "agent-replay"
        if action == "automation.trigger":
            return "workflow-simulator"
        return "simulation-engine"
