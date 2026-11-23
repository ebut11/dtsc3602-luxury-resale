const api = "https://ebut11--luxury-resale-d4-web.us-east.modal.run";
const form = document.querySelector("#listing");
const selectOptions = {
  brand: ["Balenciaga", "Breitling", "Burberry", "Chanel", "David Yurman",
    "Dolce & Gabbana", "Gucci", "Louis Vuitton", "Omega", "Saint Laurent", "Tiffany & Co."],
  item_type: ["Accessory", "Handbag", "Jewelry", "Shoes", "Watch"],
  condition: ["Fair", "Good", "Very Good", "Great", "Excellent", "Pristine"],
  age_band: ["", "5 or less", "6-10", "11-20", "Over 20"],
};
for (const [field, values] of Object.entries(selectOptions)) {
  const select = form.elements.namedItem(field);
  select.replaceChildren(...values.map(value => new Option(value || "Unknown", value)));
}
form.elements.brand.value = "Gucci";
form.elements.item_type.value = "Handbag";
form.elements.condition.value = "Very Good";

const button = form.querySelector("button");
const status = document.querySelector("#status");
const error = document.querySelector("#error");
const prediction = document.querySelector("#prediction");
const warnings = document.querySelector("#warnings");
const money = new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" });
const percent = value => `${value.toFixed(2)}%`;
const baselineRequest = fetch("./brand-medians.json")
  .then(response => response.ok ? response.json() : null)
  .catch(() => null);

form.addEventListener("input", () => {
  if (button.disabled) return;
  prediction.hidden = true;
  error.hidden = true;
  status.textContent = "Select Get estimate to check these details.";
});

form.addEventListener("submit", async event => {
  event.preventDefault();
  if (button.disabled) return;

  const fields = new FormData(form);
  const listing = Object.fromEntries(fields);
  listing.age_band = listing.age_band || null;
  listing.estimated_retail_price = Number(listing.estimated_retail_price);

  const controls = [...form.querySelectorAll("select, input, button")];
  controls.forEach(control => { control.disabled = true; });
  button.textContent = "Getting estimate…";
  error.hidden = true;
  prediction.hidden = true;
  status.textContent = "Getting your live estimate…";

  try {
    const response = await fetch(`${api}/predict`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(listing),
      signal: AbortSignal.timeout(45000),
    });
    if (response.status === 422) {
      throw new Error("The model rejected one or more item details. Check the form and try again.");
    }
    if (!response.ok) {
      throw new Error("The prediction service is temporarily unavailable. Try again in a moment.");
    }
    const result = await response.json();
    if (!Number.isFinite(result.predicted_percentage)
      || !Number.isFinite(result.predicted_asking_price) || !Array.isArray(result.warnings)) {
      throw new Error("The prediction service returned an incomplete result. Try again.");
    }

    document.querySelector("#price").textContent = money.format(result.predicted_asking_price);
    document.querySelector("#percentage").textContent = `${percent(result.predicted_percentage)} of estimated retail`;

    const baseline = await baselineRequest;
    const brandMedian = baseline?.medians[listing.brand];
    document.querySelector("#comparison-label").textContent =
      baseline && !Number.isFinite(brandMedian) ? "Overall training median" : "Training brand median";
    const reference = brandMedian ?? baseline?.overall;
    document.querySelector("#baseline").textContent = Number.isFinite(reference) ? percent(reference) : "Unavailable";

    warnings.replaceChildren(...result.warnings.map(message => {
      const item = document.createElement("li");
      item.textContent = message;
      return item;
    }));
    warnings.hidden = result.warnings.length === 0;
    status.textContent = `${listing.brand} · ${listing.item_type} · ${listing.condition}`;
    prediction.hidden = false;
  } catch (problem) {
    status.textContent = "";
    error.textContent = problem.name === "TimeoutError"
      ? "The live estimate took too long. Try again."
      : problem instanceof TypeError
        ? "Couldn’t reach the prediction service. Check your connection and try again."
        : problem.message;
    error.hidden = false;
  } finally {
    controls.forEach(control => { control.disabled = false; });
    button.textContent = "Get estimate";
  }
});
