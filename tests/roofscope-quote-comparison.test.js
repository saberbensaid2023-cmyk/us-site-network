const test = require("node:test");
const assert = require("node:assert/strict");
const { compareQuotes } = require("../sites/roofscope/quote-comparison.js");
const categories = [{ id: "tearoff", label: "Tear-off" }, { id: "shingles", label: "Shingles" }, { id: "warranty", label: "Warranty" }];

test("compares per-square arithmetic and flags scope differences", () => {
  const result = compareQuotes({
    quoteA: { name: "A", total: 12000, items: [{ id: "tearoff", status: "included", amount: 1500 }, { id: "shingles", status: "included", amount: null }, { id: "warranty", status: "unclear", amount: null }] },
    quoteB: { name: "B", total: 15000, items: [{ id: "tearoff", status: "excluded", amount: null }, { id: "shingles", status: "included", amount: 8000 }, { id: "warranty", status: "included", amount: null }] },
    roofingSquares: 20, categories
  });
  assert.equal(result.pricePerSquareA, 600);
  assert.equal(result.pricePerSquareB, 750);
  assert.equal(result.differences[0].statusDiffers, true);
  assert.equal(result.differences[1].amountDiffers, false);
  assert.equal(result.differences[2].statusDiffers, true);
});

test("rejects invalid quote totals and roof quantity", () => {
  const quote = { name: "A", total: 100, items: [] };
  assert.throws(() => compareQuotes({ quoteA: quote, quoteB: { ...quote, name: "B" }, roofingSquares: 0, categories }), RangeError);
  assert.throws(() => compareQuotes({ quoteA: { ...quote, total: -1 }, quoteB: { ...quote, name: "B" }, roofingSquares: 10, categories }), RangeError);
});

test("missing quote item is treated as unclear, not included", () => {
  const result = compareQuotes({
    quoteA: { name: "A", total: 100, items: [] },
    quoteB: { name: "B", total: 110, items: [{ id: "tearoff", status: "included", amount: null }] },
    roofingSquares: 1, categories: [categories[0]]
  });
  assert.equal(result.differences[0].statusA, "unclear");
  assert.equal(result.differences[0].statusDiffers, true);
});

test("rejects negative separately listed amounts and unknown statuses", () => {
  const quote = { name: "A", total: 100, items: [{ id: "tearoff", status: "included", amount: -5 }] };
  assert.throws(() => compareQuotes({ quoteA: quote, quoteB: { name: "B", total: 110, items: [] }, roofingSquares: 1, categories }), RangeError);
  const invalid = { name: "A", total: 100, items: [{ id: "tearoff", status: "maybe", amount: null }] };
  assert.throws(() => compareQuotes({ quoteA: invalid, quoteB: { name: "B", total: 110, items: [] }, roofingSquares: 1, categories }), TypeError);
});

test("uses each contractor's own measured roof quantity when supplied", () => {
  const result = compareQuotes({
    quoteA: { name: "A", total: 12000, items: [] },
    quoteB: { name: "B", total: 15000, items: [] },
    roofingSquares: 20,
    roofingSquaresA: 18,
    roofingSquaresB: 22,
    categories: [categories[0]]
  });
  assert.equal(result.roofingSquaresA, 18);
  assert.equal(result.roofingSquaresB, 22);
  assert.equal(result.roofingSquaresDiffer, true);
  assert.equal(result.pricePerSquareA, 12000 / 18);
  assert.equal(result.pricePerSquareB, 15000 / 22);
  const sameQuantity = compareQuotes({
    quoteA: { name: "A", total: 12000, items: [] },
    quoteB: { name: "B", total: 15000, items: [] },
    roofingSquaresA: 20,
    roofingSquaresB: 20,
    categories: [categories[0]]
  });
  assert.equal(sameQuantity.roofingSquaresDiffer, false);
});

test("rejects invalid contractor-specific roof quantities", () => {
  const quoteA = { name: "A", total: 100, items: [] };
  const quoteB = { name: "B", total: 110, items: [] };
  assert.throws(() => compareQuotes({ quoteA, quoteB, roofingSquares: 20, roofingSquaresA: 0, categories }), RangeError);
});


test("allows two manually entered roof quantities without a calculator result", () => {
  const result = compareQuotes({
    quoteA: { name: "A", total: 12000, items: [] },
    quoteB: { name: "B", total: 15000, items: [] },
    roofingSquaresA: 18,
    roofingSquaresB: 22,
    categories: [categories[0]]
  });
  assert.equal(result.pricePerSquareA, 12000 / 18);
  assert.equal(result.pricePerSquareB, 15000 / 22);
  assert.equal(result.roofingSquaresDiffer, true);
});

test("enforces documented upper limits in the comparison engine", () => {
  const quoteA = { name: "A", total: 100000001, items: [] };
  const quoteB = { name: "B", total: 110, items: [] };
  assert.throws(() => compareQuotes({ quoteA, quoteB, roofingSquares: 20, categories }), RangeError);
  assert.throws(() => compareQuotes({
    quoteA: { name: "A", total: 100, items: [{ id: "tearoff", status: "included", amount: 100000001 }] },
    quoteB, roofingSquares: 20, categories
  }), RangeError);
  assert.throws(() => compareQuotes({
    quoteA: { name: "A", total: 100, items: [] },
    quoteB, roofingSquaresA: 1000001, roofingSquaresB: 20, categories
  }), RangeError);
});
