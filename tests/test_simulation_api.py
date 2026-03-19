from __future__ import annotations


def test_list_seed_scenarios(client):
    response = client.get("/api/scenarios")

    assert response.status_code == 200
    payload = response.json()

    assert len(payload["items"]) >= 2
    assert {item["scenario_id"] for item in payload["items"]} >= {"scenario-001", "scenario-002"}


def test_run_seed_scenario_is_deterministic(client):
    first = client.post("/api/runs", json={"scenario_id": "scenario-001"})
    second = client.post("/api/runs", json={"scenario_id": "scenario-001"})

    assert first.status_code == 200
    assert second.status_code == 200

    run_one = first.json()
    run_two = second.json()

    assert run_one["results"][0]["summary"] == run_two["results"][0]["summary"]
    assert run_one["results"][1]["summary"] == run_two["results"][1]["summary"]
    assert run_one["total_cost_usd"] == run_two["total_cost_usd"]
    assert run_one["overall_risk_score"] == run_two["overall_risk_score"]


def test_failure_injection_scenario_blocks_action(client):
    response = client.post("/api/runs", json={"scenario_id": "scenario-002"})

    assert response.status_code == 200
    payload = response.json()

    assert payload["status"] == "attention_required"
    assert payload["results"][0]["status"] == "blocked"
    assert "approval" in payload["results"][0]["summary"].lower()


def test_compare_expected_vs_actual_outcomes(client):
    baseline = client.post("/api/runs", json={"scenario_id": "scenario-001"}).json()
    client.post(
        "/api/scenarios",
        json={
            "name": "Failure clone",
            "description": "Clone with timeout on last step",
            "kind": "workflow",
            "tags": ["clone"],
            "steps": [
                {
                    "step_id": "step-001",
                    "name": "Research target workflow",
                    "step_type": "agent",
                    "action": "agent.research",
                    "input_payload": {"topic": "lighting automation pack"},
                    "estimated_cost_usd": 0.14,
                    "estimated_duration_ms": 340,
                    "risk_level": "low",
                    "failure_mode": "none",
                    "expectation": {"summary_contains": "research brief", "status": "completed"}
                },
                {
                    "step_id": "step-002",
                    "name": "Install marketplace skill",
                    "step_type": "skill",
                    "target_id": "vapi-market-01",
                    "action": "skill.install",
                    "input_payload": {"skill_name": "NightShift Scene Pack"},
                    "estimated_cost_usd": 0.02,
                    "estimated_duration_ms": 220,
                    "risk_level": "medium",
                    "failure_mode": "none",
                    "expectation": {"summary_contains": "installed", "status": "completed"}
                },
                {
                    "step_id": "step-003",
                    "name": "Adjust studio lighting",
                    "step_type": "device",
                    "target_id": "vdev-light-01",
                    "action": "device.command",
                    "input_payload": {"capability": "light.set_brightness", "brightness": 35},
                    "estimated_cost_usd": 0.0,
                    "estimated_duration_ms": 160,
                    "risk_level": "medium",
                    "failure_mode": "timeout",
                    "expectation": {"summary_contains": "executed", "status": "completed"}
                }
            ]
        },
    )
    mutated = client.post("/api/runs", json={"scenario_id": "scenario-003"}).json()

    response = client.post(
        "/api/compare",
        json={
            "expected_run_id": baseline["run_id"],
            "actual_run_id": mutated["run_id"],
        },
    )

    assert response.status_code == 200
    items = response.json()["items"]

    assert any(item["step_id"] == "step-003" and item["matched"] is False for item in items)
