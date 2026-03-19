# Scenario Templates

## Included Templates

### `scenario-001` - Agent research to marketplace install

Purpose:

- simulate an agent research task
- simulate a marketplace skill install
- simulate a device action after install

This is the happy-path baseline for validating workflow composition and cost estimation.

### `scenario-002` - Failure injection on camera stream

Purpose:

- simulate a high-risk device action
- block it in the sandbox with an approval requirement
- verify that the run is flagged before production execution

This is the guardrail template for risky device behavior.

## Template Format

Each scenario is stored as JSON under `scenarios/` and includes:

- scenario identity and description
- simulation kind
- deterministic seed
- tags
- ordered steps

Each step includes:

- step type
- action name
- target reference
- input payload
- estimated cost and duration
- risk level
- failure mode
- expected outcome

## Recommended Additions

- multi-agent task handoff scenario
- marketplace install rollback scenario
- automation loop with rate-limit backoff
- device batch action with one offline node
- paid API integration with spend threshold checks
