# null-sim-lab

`null-sim-lab` is the pre-execution simulation environment for the Parad0x ecosystem. It lets operators test workflows, automations, agents, marketplace skills, and device actions before pushing anything into production.

## Scope

This repo is for sandboxed simulation and replay:

- workflow simulation
- virtual devices and fake APIs
- agent behavior replay
- cost estimation
- failure injection
- risk scoring
- expected vs actual comparison
- scenario builder UI
- replayable simulation history

It is not an observability platform and it is not runtime logging infrastructure.

## Features

- Modular simulation engine with typed scenario definitions
- Seeded virtual targets for devices and APIs
- Deterministic replay using scenario seeds
- Scenario templates stored as JSON
- Browser UI for selecting, cloning, and running scenarios
- Run history with replayable outputs
- Cost, duration, and risk summaries per run
- Failure injection modes for timeout, rate limit, offline devices, malformed responses, and approval blocks

## Repo Layout

```text
null-sim-lab/
├── docs/
│   ├── ARCHITECTURE.md
│   └── SCENARIOS.md
├── scenarios/
│   ├── agent_workflow.json
│   └── failure_injection.json
├── simlab/
│   ├── api/app.py
│   ├── engine/
│   │   ├── simulator.py
│   │   └── store.py
│   ├── web/static/
│   │   ├── app.js
│   │   ├── index.html
│   │   └── styles.css
│   └── models.py
└── tests/
```

## Local Demo

```powershell
cd null-sim-lab
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e .[dev]
uvicorn simlab.api.app:app --reload
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000).

Demo flow:

1. Inspect the seeded scenarios.
2. Select `Agent research to marketplace install`.
3. Run it and review the cost, risk, and expected-vs-actual results.
4. Clone the selected scenario in the UI to create a mutated version with a failure injection.
5. Re-run and compare how the simulated outcome changes before production rollout.

## API Summary

- `GET /api/scenarios` - list available scenarios
- `GET /api/scenarios/{scenario_id}` - inspect a scenario
- `POST /api/scenarios` - create a scenario
- `GET /api/targets` - list virtual devices and fake APIs
- `GET /api/runs` - list replayable history
- `POST /api/runs` - execute a scenario simulation
- `POST /api/compare` - compare two simulation runs

## Tests

Run:

```powershell
pytest
```

Coverage includes:

- scenario listing and creation
- deterministic replay on seeded scenarios
- failure injection behavior
- expected-vs-actual run comparison
- not-found failure paths

## Docs

- [Architecture](./docs/ARCHITECTURE.md)
- [Scenario templates](./docs/SCENARIOS.md)
