const form = document.getElementById("predict-form");
const submitBtn = document.getElementById("submit-btn");
const resultBox = document.getElementById("result");
const errorBox = document.getElementById("error");
const placeholderBox = document.getElementById("placeholder");
const predictedValueEl = document.getElementById("predicted-value");
const probBarsEl = document.getElementById("prob-bars");

// Served from the same FastAPI app, so a relative path works everywhere.
// If testing via Live Server on a different port, change this to your
// backend's full address, e.g. "http://127.0.0.1:8000/predict".
const API_URL = "/predict";

form.addEventListener("submit", async (e) => {
  e.preventDefault();

  resultBox.classList.add("hidden");
  errorBox.classList.add("hidden");
  submitBtn.disabled = true;
  submitBtn.querySelector(".btn-label").textContent = "Predicting…";

  const formData = new FormData(form);

  const payload = {
    latitude: parseFloat(formData.get("latitude")),
    longitude: parseFloat(formData.get("longitude")),
    price: parseFloat(formData.get("price")),
    minimum_nights: parseInt(formData.get("minimum_nights"), 10),
    number_of_reviews: parseInt(formData.get("number_of_reviews"), 10),
    reviews_per_month: parseFloat(formData.get("reviews_per_month")),
    calculated_host_listings_count: parseInt(formData.get("calculated_host_listings_count"), 10),
    availability_365: parseInt(formData.get("availability_365"), 10),
    neighbourhood_group: formData.get("neighbourhood_group"),
    neighbourhood: formData.get("neighbourhood"),
  };

  try {
    const response = await fetch(API_URL, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    if (!response.ok) {
      const errData = await response.json().catch(() => ({}));
      throw new Error(errData.detail || `Request failed with status ${response.status}`);
    }

    const data = await response.json();
    revealResult(data);
  } catch (err) {
    errorBox.textContent = `Error: ${err.message}`;
    errorBox.classList.remove("hidden");
  } finally {
    submitBtn.disabled = false;
    submitBtn.querySelector(".btn-label").textContent = "Predict Room Type";
  }
});

function revealResult(data) {
  placeholderBox.classList.add("hidden");
  predictedValueEl.textContent = data.Predicted_room_type;

  // Sort classes by probability, highest first, so the bars read top-to-bottom.
  const entries = Object.entries(data.Probability).sort((a, b) => b[1] - a[1]);

  probBarsEl.innerHTML = "";
  entries.forEach(([label, prob], index) => {
    const pct = (prob * 100).toFixed(1);

    const row = document.createElement("div");
    row.className = "prob-row";
    row.style.animationDelay = `${index * 0.08}s`;

    row.innerHTML = `
      <div class="prob-row-header">
        <span class="prob-row-name">${label}</span>
        <span class="prob-row-pct">${pct}%</span>
      </div>
      <div class="prob-track">
        <div class="prob-fill" style="width: 0%"></div>
      </div>
    `;

    probBarsEl.appendChild(row);

    // Animate the fill in on the next frame so the transition actually plays.
    requestAnimationFrame(() => {
      const fill = row.querySelector(".prob-fill");
      fill.style.width = `${pct}%`;
    });
  });

  resultBox.classList.remove("hidden");
}