const state = {
  scenarios: [],
  targets: [],
  runs: [],
  selectedScenarioId: null,
  latestRun: null,
};

async function request(url, options = {}) {
  const response = await fetch(url, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!response.ok) {
    const payload = await response.json().catch(() => ({ detail: "Request failed" }));
    throw new Error(payload.detail || "Request failed");
  }
  return response.json();
}

function money(value) {
  return `$${Number(value).toFixed(2)}`;
}

function renderTargets() {
  const container = document.getElementById("targets");
  container.innerHTML = state.targets.map((item) => `
    <article class="target-card">
      <strong>${item.name}</strong>
      <span>${item.target_type} · ${item.provider}</span>
      <small>${item.capabilities.join(", ")}</small>
    </article>
  `).join("");
}

function renderScenarios() {
  const container = document.getElementById("scenario-list");
  document.getElementById("scenario-count").textContent = String(state.scenarios.length);
  container.innerHTML = state.scenarios.map((item) => `
    <button class="scenario-card ${item.scenario_id === state.selectedScenarioId ? "selected" : ""}" data-scenario-id="${item.scenario_id}">
      <strong>${item.name}</strong>
      <span>${item.kind}</span>
      <small>${item.description}</small>
      <small>${item.tags.join(", ")}</small>
    </button>
  `).join("");
  container.querySelectorAll("[data-scenario-id]").forEach((node) => {
    node.addEventListener("click", () => {
      state.selectedScenarioId = node.dataset.scenarioId;
      renderScenarios();
      renderScenarioDetail();
    });
  });
}

function renderScenarioDetail() {
  const scenario = state.scenarios.find((item) => item.scenario_id === state.selectedScenarioId);
  const container = document.getElementById("scenario-detail");
  if (!scenario) {
    container.innerHTML = "<p>Select a scenario.</p>";
    return;
  }
  container.innerHTML = `
    <article class="detail-card">
      <h3>${scenario.name}</h3>
      <p>${scenario.description}</p>
      ${scenario.steps.map((step) => `
        <div class="step-row">
          <div>
            <strong>${step.name}</strong>
            <span>${step.action}</span>
          </div>
          <div>
            <span>${step.failure_mode}</span>
            <small>${money(step.estimated_cost_usd)} · ${step.estimated_duration_ms} ms · risk ${step.risk_level}</small>
          </div>
        </div>
      `).join("")}
    </article>
  `;
}

function renderRunDetail() {
  const container = document.getElementById("run-detail");
  if (!state.latestRun) {
    container.innerHTML = "<p>Run a scenario to inspect expected vs actual output.</p>";
    return;
  }
  document.getElementById("latest-cost").textContent = money(state.latestRun.total_cost_usd);
  document.getElementById("latest-risk").textContent = String(state.latestRun.overall_risk_score);
  container.innerHTML = `
    <article class="detail-card">
      <h3>${state.latestRun.scenario_name}</h3>
      <p>Status: <strong>${state.latestRun.status}</strong></p>
      ${state.latestRun.results.map((step) => `
        <div class="step-row ${step.matched_expectation ? "ok" : "warn"}">
          <div>
            <strong>${step.name}</strong>
            <span>${step.summary}</span>
          </div>
          <div>
            <span>${step.status}</span>
            <small>${money(step.actual_cost_usd)} · ${step.duration_ms} ms · ${step.tool_used}</small>
          </div>
        </div>
      `).join("")}
    </article>
  `;
}

function renderHistory() {
  const container = document.getElementById("history");
  document.getElementById("run-count").textContent = String(state.runs.length);
  container.innerHTML = state.runs.map((run) => `
    <article class="history-card">
      <strong>${run.run_id}</strong>
      <span>${run.scenario_name}</span>
      <small>${run.status} · ${money(run.total_cost_usd)} · risk ${run.overall_risk_score}</small>
    </article>
  `).join("");
}

async function runSelectedScenario() {
  if (!state.selectedScenarioId) {
    return;
  }
  state.latestRun = await request("/api/runs", {
    method: "POST",
    body: JSON.stringify({ scenario_id: state.selectedScenarioId }),
  });
  const runs = await request("/api/runs");
  state.runs = runs.items;
  renderRunDetail();
  renderHistory();
}

async function cloneScenario() {
  const scenario = state.scenarios.find((item) => item.scenario_id === state.selectedScenarioId);
  if (!scenario) {
    return;
  }
  const clone = {
    name: `${scenario.name} clone`,
    description: `${scenario.description} (cloned in UI demo)`,
    kind: scenario.kind,
    tags: [...scenario.tags, "cloned"],
    steps: scenario.steps.map((step, index) => ({
      ...step,
      step_id: `clone-step-${index + 1}`,
      failure_mode: index === scenario.steps.length - 1 ? "timeout" : step.failure_mode,
    })),
  };
  const created = await request("/api/scenarios", {
    method: "POST",
    body: JSON.stringify(clone),
  });
  state.scenarios = [...state.scenarios, created];
  state.selectedScenarioId = created.scenario_id;
  renderScenarios();
  renderScenarioDetail();
}

async function hydrate() {
  const [scenarios, targets, runs] = await Promise.all([
    request("/api/scenarios"),
    request("/api/targets"),
    request("/api/runs"),
  ]);
  state.scenarios = scenarios.items;
  state.targets = targets.items;
  state.runs = runs.items;
  state.selectedScenarioId = state.scenarios[0]?.scenario_id ?? null;
  renderTargets();
  renderScenarios();
  renderScenarioDetail();
  renderRunDetail();
  renderHistory();
}

document.getElementById("run-selected").addEventListener("click", runSelectedScenario);
document.getElementById("create-scenario").addEventListener("click", cloneScenario);
hydrate().catch((error) => {
  document.body.innerHTML = `<pre>${error.message}</pre>`;
});
