# Architecture

## System Diagram

```mermaid
flowchart LR
    UI["Scenario builder UI"] --> API["FastAPI API"]
    API --> Store["SimulationStore"]
    Store --> Engine["SimulationEngine"]
    Store --> Seeds["Scenario templates"]
    Engine --> Targets["Virtual devices + fake APIs"]
    Engine --> Replay["Replay history"]
    Engine --> Compare["Expected vs actual diff"]
```

## Main Components

### `simlab/models.py`

Typed schemas for scenarios, steps, virtual targets, run outputs, diffs, and API requests.

### `simlab/engine/simulator.py`

Pure simulation engine that:

- executes scenario steps
- applies deterministic timing jitter from a seed
- injects failures
- estimates cost
- computes risk scores
- produces diff-friendly run artifacts

### `simlab/engine/store.py`

In-memory coordination layer for:

- seeded virtual targets
- scenario templates
- replayable run history
- scenario creation
- run comparison

### `simlab/api/app.py`

FastAPI entrypoint that exposes the simulation API and serves the local UI.

### `simlab/web/static/`

Lightweight operator UI for:

- selecting scenarios
- cloning and mutating templates
- running simulations
- reviewing results and history

## Design Decisions

### Deterministic replay

Each scenario carries a `deterministic_seed`. The engine uses that seed to produce repeatable timing jitter and stable run outputs where the simulation path is otherwise unchanged.

### Modular targets

The engine works against `VirtualTarget` records instead of hardcoded providers. That keeps device, API, and skill simulations on one contract.

### Failure injection as first-class input

Every step declares a `failure_mode`. That makes timeout, offline, rate-limit, and approval-block testing part of the scenario, not an afterthought.

### Comparison-friendly outputs

Every run stores step-level output and a normalized diff record. That makes it straightforward to compare baseline scenarios with mutated scenarios.
