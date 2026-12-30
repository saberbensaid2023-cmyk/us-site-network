(() => {
  const form = document.querySelector("#roof-form");
  const results = document.querySelector("#results");
  const quoteResult = document.querySelector("#quote-result");
  const number = (id) => Number(document.querySelector(id).value);
  const fmt = (value, digits = 0) => new Intl.NumberFormat("en-US", { maximumFractionDigits: digits }).format(value);

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    if (!form.reportValidity()) return;
    const footprint = number("#footprint");
    const pitchRise = number("#pitch");
    const wastePercent = number("#waste");
    const quoteRaw = document.querySelector("#quote").value.trim();
    let result;
    try {
      result = window.RoofScopeCalculator.calculateRoof({ footprint, pitchRise, wastePercent });
    } catch (error) {
      return;
    }

    document.querySelector("#surface").textContent = fmt(result.roofSurfaceSqFt) + " sq ft";
    document.querySelector("#adjusted").textContent = fmt(result.adjustedAreaSqFt) + " sq ft";
    document.querySelector("#squares").textContent = fmt(result.roofingSquares, 2);
    document.querySelector("#formula").textContent =
      "Calculation: " + fmt(footprint) + " sq ft footprint × " + result.pitchMultiplier.toFixed(3) +
      " pitch factor × " + (1 + wastePercent / 100).toFixed(2) + " waste factor.";
    if (quoteRaw !== "" && Number(quoteRaw) >= 0) {
      const quote = Number(quoteRaw);
      quoteResult.hidden = false;
      quoteResult.textContent = "Your quote works out to $" + fmt(quote / result.roofingSquares, 2) +
        " per roofing square, based on the measurements and waste allowance above. This is arithmetic only — not a market-price or fairness assessment.";
    } else {
      quoteResult.hidden = true;
      quoteResult.textContent = "";
    }
    results.hidden = false;
    results.scrollIntoView({ behavior: "smooth", block: "nearest" });
  });

  document.querySelector("#reset").addEventListener("click", () => {
    form.reset();
    results.hidden = true;
    quoteResult.hidden = true;
  });
})();
