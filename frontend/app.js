// Synthetic examples copied from examples/flag.json and examples/no_flag.json.
const presets = {
  "high": {
    "LIMIT_BAL": 20000,
    "PAY_0": 2,
    "PAY_2": 2,
    "PAY_3": 2,
    "PAY_4": 2,
    "PAY_5": 2,
    "PAY_6": 2,
    "BILL_AMT1": 15000,
    "BILL_AMT2": 15000,
    "BILL_AMT3": 15000,
    "BILL_AMT4": 15000,
    "BILL_AMT5": 15000,
    "BILL_AMT6": 15000,
    "PAY_AMT1": 100,
    "PAY_AMT2": 100,
    "PAY_AMT3": 100,
    "PAY_AMT4": 100,
    "PAY_AMT5": 100,
    "PAY_AMT6": 100,
    "SEX": 2,
    "EDUCATION": 5,
    "MARRIAGE": 0,
    "AGE": 25
  },
  "low": {
    "LIMIT_BAL": 500000,
    "PAY_0": 0,
    "PAY_2": 0,
    "PAY_3": 0,
    "PAY_4": 0,
    "PAY_5": 0,
    "PAY_6": 0,
    "BILL_AMT1": 40000,
    "BILL_AMT2": 40000,
    "BILL_AMT3": 40000,
    "BILL_AMT4": 40000,
    "BILL_AMT5": 40000,
    "BILL_AMT6": 40000,
    "PAY_AMT1": 40000,
    "PAY_AMT2": 40000,
    "PAY_AMT3": 40000,
    "PAY_AMT4": 40000,
    "PAY_AMT5": 40000,
    "PAY_AMT6": 40000,
    "SEX": 2,
    "EDUCATION": 2,
    "MARRIAGE": 1,
    "AGE": 40
  }
};
const form = document.querySelector("#risk-form");
const submit = document.querySelector("#submit");
const result = document.querySelector("#result");
const status = document.querySelector("#request-status");
const error = document.querySelector("#request-error");
const errorFields = document.querySelector("#error-fields");
const presetButtons = document.querySelectorAll("[data-preset]");

function setPreset(name) {
  for (const [key, value] of Object.entries(presets[name])) {
    const field = form.elements.namedItem(key);
    if (field instanceof HTMLSelectElement) {
      field.querySelector("[data-raw-code]")?.remove();
      // Retain the raw fixture value when it is outside the regular choices.
      if (![...field.options].some((option) => option.value === String(value))) {
        const option = new Option(`Other (raw code ${value})`, value);
        option.dataset.rawCode = "";
        field.add(option);
      }
    }
    field.value = String(value);
  }
  document.querySelector("#preset-status").textContent =
    `Synthetic ${name}-risk example loaded. You can edit it before checking risk.`;
  error.hidden = true;
  result.hidden = true;
}

function fieldLabel(field) {
  return field.labels[0].firstChild.textContent.trim();
}

function showError(message, fields = []) {
  document.querySelector("#error-message").textContent = message;
  errorFields.replaceChildren(...fields.map((text) => {
    const item = document.createElement("li");
    item.textContent = text;
    return item;
  }));
  errorFields.hidden = fields.length === 0;
  error.hidden = false;
  error.focus();
}

function validationMessages(details) {
  if (!Array.isArray(details)) return [];
  return details.flatMap(({ loc, type }) => {
    const key = Array.isArray(loc) ? loc.at(-1) : null;
    const field = typeof key === "string" ? form.elements.namedItem(key) : null;
    if (!(field instanceof HTMLInputElement || field instanceof HTMLSelectElement)) return [];
    const label = fieldLabel(field);
    if (type === "missing") return [`${label} is required.`];
    if (field instanceof HTMLSelectElement) return [`Choose a listed value for ${label}.`];
    if (field.min !== "" && field.max !== "") {
      return [`${label} must be a whole number from ${field.min} to ${field.max}.`];
    }
    if (field.min !== "") return [`${label} must be a whole number of at least ${field.min}.`];
    return [`${label} must be a whole number.`];
  });
}

function showResult(data) {
  const title = document.querySelector("#decision");
  title.textContent = data.decision === "flag" ? "Flagged for review" : "Not flagged";
  document.querySelector("#probability").textContent = `${(data.risk_probability * 100).toFixed(1)}%`;
  document.querySelector("#threshold").textContent = data.threshold.toFixed(5);
  document.querySelector("#fill").style.width = `${data.risk_probability * 100}%`;
  document.querySelector("#marker").style.left = `${data.threshold * 100}%`;
  document.querySelector("#disclaimer").textContent = data.disclaimer;
  result.hidden = false;
  title.focus();
}

function setLoading(loading) {
  for (const control of [...form.elements, ...presetButtons]) control.disabled = loading;
  submit.textContent = loading ? "Checking risk…" : "Check risk";
  status.textContent = loading ? "Sending the request…" : "";
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  error.hidden = true;
  result.hidden = true;
  const values = new FormData(form);
  const record = {};
  for (const [key, value] of values) {
    const parsed = Number(value);
    if (value.trim() === "" || !Number.isSafeInteger(parsed)) {
      const label = fieldLabel(form.elements.namedItem(key));
      showError(`${label} must be a whole number the browser can represent exactly.`);
      return;
    }
    record[key] = parsed;
  }

  const controller = new AbortController();
  setLoading(true);
  const wakeTimer = setTimeout(() => {
    status.textContent = "Waking up the free server, this can take about a minute";
  }, 4000);
  const timeout = setTimeout(() => controller.abort(), 90000);
  try {
    const response = await fetch("/predict", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(record),
      signal: controller.signal,
    });
    if (response.status === 422) {
      const body = await response.json().catch(() => ({}));
      showError("Check the form and try again.", validationMessages(body.detail));
    } else if (response.status === 503) {
      showError("The model is not available right now");
    } else if (!response.ok) {
      showError("The server could not complete the request. Please try again.");
    } else {
      showResult(await response.json());
    }
  } catch (requestError) {
    showError(requestError.name === "AbortError"
      ? "The request took too long. Please try again."
      : "Could not reach the server. Check your connection and try again.");
  } finally {
    clearTimeout(wakeTimer);
    clearTimeout(timeout);
    setLoading(false);
  }
});

function addMetric(table, label, value) {
  const row = document.createElement("tr");
  const heading = document.createElement("th");
  heading.scope = "row";
  heading.textContent = label;
  const cell = document.createElement("td");
  cell.textContent = value;
  row.append(heading, cell);
  table.append(row);
}

async function loadStats() {
  const message = document.querySelector("#stats-status");
  try {
    const response = await fetch("/static/stats.json");
    if (!response.ok) throw new Error("Stats unavailable");
    const { test, validation } = await response.json();
    document.querySelector("#test-cutoff").textContent = test.threshold.toFixed(5);
    const metrics = document.querySelector("#test-metrics");
    addMetric(metrics, "Precision", test.precision.toFixed(3));
    addMetric(metrics, "Recall", test.recall.toFixed(3));
    addMetric(metrics, "Average precision", test.average_precision.toFixed(3));
    addMetric(metrics, "Missed defaults", test.false_negatives.toLocaleString("en"));
    addMetric(metrics, "False alerts", test.false_positives.toLocaleString("en"));
    const comparison = document.querySelector("#validation-metrics");
    addMetric(comparison, "Gradient boosting", validation.selected_average_precision.toFixed(3));
    addMetric(comparison, "Most-frequent dummy", validation.dummy_average_precision.toFixed(3));
    document.querySelector("#stats").hidden = false;
    message.hidden = true;
  } catch {
    message.textContent = "Evaluation summary is unavailable right now.";
  }
}

for (const button of presetButtons) {
  button.addEventListener("click", () => setPreset(button.dataset.preset));
}

loadStats();
