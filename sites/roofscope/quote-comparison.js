(function (root) {
  "use strict";
  const ALLOWED_STATUSES = new Set(["included", "excluded", "unclear", "na"]);
  function validateQuote(quote) {
    if (!quote || typeof quote.name !== "string" || !quote.name.trim()) throw new TypeError("Each quote needs a name.");
    if (!Number.isFinite(quote.total) || quote.total < 0 || quote.total > 100000000) throw new RangeError("Quote totals must be between $0 and $100,000,000.");
    if (!Array.isArray(quote.items)) throw new TypeError("Quote items must be an array.");
    const seen = new Set();
    for (const item of quote.items) {
      if (!item || typeof item.id !== "string" || !item.id || seen.has(item.id)) throw new TypeError("Quote item IDs must be unique non-empty strings.");
      seen.add(item.id);
      if (!ALLOWED_STATUSES.has(item.status)) throw new TypeError("Quote item status is invalid.");
      if (item.amount !== null && (!Number.isFinite(item.amount) || item.amount < 0 || item.amount > 100000000)) throw new RangeError("Separate item amounts must be between $0 and $100,000,000.");
    }
  }
  function compareQuotes({ quoteA, quoteB, roofingSquares, roofingSquaresA, roofingSquaresB, categories }) {
    const squaresA = roofingSquaresA === undefined ? roofingSquares : roofingSquaresA;
    const squaresB = roofingSquaresB === undefined ? roofingSquares : roofingSquaresB;
    if (!Number.isFinite(squaresA) || squaresA <= 0 || squaresA > 1000000 || !Number.isFinite(squaresB) || squaresB <= 0 || squaresB > 1000000) throw new RangeError("Each quote needs a roofing-square quantity greater than zero and no more than 1,000,000.");
    validateQuote(quoteA);
    validateQuote(quoteB);
    if (!Array.isArray(categories) || !categories.length) throw new TypeError("At least one comparison category is required.");
    const a = new Map(quoteA.items.map((item) => [item.id, item]));
    const b = new Map(quoteB.items.map((item) => [item.id, item]));
    const differences = categories.map((category) => {
      const itemA = a.get(category.id) || { status: "unclear", amount: null };
      const itemB = b.get(category.id) || { status: "unclear", amount: null };
      const amountA = Number.isFinite(itemA.amount) ? itemA.amount : null;
      const amountB = Number.isFinite(itemB.amount) ? itemB.amount : null;
      return {
        id: category.id, label: category.label,
        statusDiffers: itemA.status !== itemB.status,
        amountDiffers: amountA !== null && amountB !== null && Math.abs(amountA - amountB) > 0.005,
        statusA: itemA.status, statusB: itemB.status, amountA, amountB
      };
    });
    return {
      roofingSquaresA: squaresA,
      roofingSquaresB: squaresB,
      roofingSquaresDiffer: Math.abs(squaresA - squaresB) > 0.01,
      pricePerSquareA: quoteA.total / squaresA,
      pricePerSquareB: quoteB.total / squaresB,
      totalDifference: quoteA.total - quoteB.total,
      differences
    };
  }
  if (typeof module !== "undefined" && module.exports) module.exports = { compareQuotes };
  root.RoofScopeQuoteComparison = { compareQuotes };
})(typeof globalThis !== "undefined" ? globalThis : this);
