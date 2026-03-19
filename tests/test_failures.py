from __future__ import annotations


def test_missing_scenario_returns_not_found(client):
    response = client.post("/api/runs", json={"scenario_id": "scenario-missing"})

    assert response.status_code == 404
    assert response.json()["detail"] == "scenario not found"


def test_missing_run_compare_returns_not_found(client):
    response = client.post(
        "/api/compare",
        json={"expected_run_id": "run-0001", "actual_run_id": "run-missing"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "run not found"
