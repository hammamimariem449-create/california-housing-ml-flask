const PRESETS = {
  modest: {
    MedInc: 1.95,
    HouseAge: 42,
    AveRooms: 4.3,
    AveBedrms: 1.05,
    Population: 2100,
    AveOccup: 3.4,
    Latitude: 36.74,
    Longitude: -119.78,
  },
  average: {
    MedInc: 3.87,
    HouseAge: 28,
    AveRooms: 5.4,
    AveBedrms: 1.08,
    Population: 1425,
    AveOccup: 2.9,
    Latitude: 34.05,
    Longitude: -118.24,
  },
  coastal: {
    MedInc: 8.32,
    HouseAge: 22,
    AveRooms: 6.9,
    AveBedrms: 1.04,
    Population: 980,
    AveOccup: 2.5,
    Latitude: 37.77,
    Longitude: -122.42,
  },
};

const FIELDS = [
  "MedInc",
  "HouseAge",
  "AveRooms",
  "AveBedrms",
  "Population",
  "AveOccup",
  "Latitude",
  "Longitude",
];

const form = document.getElementById("prediction-form");
const submitBtn = document.getElementById("submit-btn");
const resetBtn = document.getElementById("reset-btn");
const errorBox = document.getElementById("error-box");
const statusDot = document.getElementById("status-dot");
const statusText = document.getElementById("status-text");

const resultPlaceholder = document.getElementById("result-placeholder");
const resultContent = document.getElementById("result-content");
const priceUsdEl = document.getElementById("price-usd");
const priceRawEl = document.getElementById("price-raw");
const gaugeFillEl = document.getElementById("gauge-fill");
const usedModelEl = document.getElementById("used-model");

const historyEmpty = document.getElementById("history-empty");
const historyList = document.getElementById("history-list");

function showError(message) {
  errorBox.textContent = message;
  errorBox.classList.remove("hidden");
}

function clearError() {
  errorBox.textContent = "";
  errorBox.classList.add("hidden");
}

function applyPreset(presetKey) {
  const values = PRESETS[presetKey];
  if (!values) return;
  FIELDS.forEach((field) => {
    const input = document.getElementById(field);
    if (input) input.value = values[field];
  });
  clearError();
}

document.querySelectorAll("[data-preset]").forEach((btn) => {
  btn.addEventListener("click", () => applyPreset(btn.dataset.preset));
});

resetBtn.addEventListener("click", () => {
  applyPreset("average");
  resultContent.classList.add("hidden");
  resultPlaceholder.classList.remove("hidden");
});

async function loadApiStatusAndMetrics() {
  try {
    const [healthRes, infoRes] = await Promise.all([
      fetch("/api/health"),
      fetch("/api/model-info"),
    ]);

    if (!healthRes.ok) throw new Error("API indisponible");
    const health = await healthRes.json();
    statusDot.className = "dot online";
    statusText.textContent = `API en ligne • ${health.model_name}`;

    if (infoRes.ok) {
      const info = await infoRes.json();
      const m = info.metrics || {};
      document.getElementById("metric-mae").textContent = m.MAE ?? "—";
      document.getElementById("metric-mse").textContent = m.MSE ?? "—";
      document.getElementById("metric-rmse").textContent = m.RMSE ?? "—";
      document.getElementById("metric-r2").textContent = m.R2 ?? "—";
    }
  } catch (err) {
    statusDot.className = "dot offline";
    statusText.textContent = "API hors ligne";
  }
}

function addHistoryItem(data) {
  historyEmpty.classList.add("hidden");
  const li = document.createElement("li");
  const info = document.createElement("span");
  info.textContent = `Revenu: ${data.inputs.MedInc} | Âge: ${data.inputs.HouseAge} ans | Pièces: ${data.inputs.AveRooms}`;
  const price = document.createElement("strong");
  price.textContent = data.formatted_price_usd;
  li.appendChild(info);
  li.appendChild(price);
  historyList.prepend(li);
  while (historyList.children.length > 6) {
    historyList.removeChild(historyList.lastChild);
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  clearError();

  const payload = {};
  for (const field of FIELDS) {
    const raw = document.getElementById(field).value;
    const num = Number(raw);
    if (!Number.isFinite(num)) {
      showError(`Veuillez saisir une valeur numérique valide pour ${field}.`);
      return;
    }
    payload[field] = num;
  }

  submitBtn.disabled = true;
  submitBtn.textContent = "Calcul en cours...";

  try {
    const response = await fetch("/api/predict", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await response.json();

    if (!response.ok) {
      const details = Array.isArray(data.details) ? ` (${data.details.join(" ; ")})` : "";
      showError((data.error || "Erreur lors de la prédiction.") + details);
      return;
    }

    resultPlaceholder.classList.add("hidden");
    resultContent.classList.remove("hidden");
    priceUsdEl.textContent = data.formatted_price_usd;
    priceRawEl.textContent = data.prediction.toFixed(4);
    usedModelEl.textContent = data.model;

    const pct = Math.min(100, Math.max(4, (data.prediction / 5.0) * 100));
    gaugeFillEl.style.width = `${pct.toFixed(1)}%`;

    addHistoryItem(data);
  } catch (err) {
    showError("Impossible de contacter l'API Flask. Vérifiez que le serveur est démarré.");
  } finally {
    submitBtn.disabled = false;
    submitBtn.textContent = "Estimer la valeur du bien";
  }
});

loadApiStatusAndMetrics();
