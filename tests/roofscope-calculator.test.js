const test = require("node:test");
const assert = require("node:assert/strict");
const { calculateRoof } = require("../sites/roofscope/calculator.js");

test("known roof surface with zero pitch and no waste", () => {
  const result = calculateRoof({ footprint: 2000, pitchRise: 0, wastePercent: 0 });
  assert.equal(result.roofSurfaceSqFt, 2000);
  assert.equal(result.adjustedAreaSqFt, 2000);
  assert.equal(result.roofingSquares, 20);
});

test("applies pitch geometry and editable waste allowance", () => {
  const result = calculateRoof({ footprint: 2000, pitchRise: 6, wastePercent: 10 });
  assert.ok(Math.abs(result.pitchMultiplier - Math.sqrt(1.25)) < 1e-12);
  assert.ok(Math.abs(result.adjustedAreaSqFt - 2459.674775249769) < 1e-9);
  assert.ok(Math.abs(result.roofingSquares - 24.59674775249769) < 1e-10);
});

test("rejects invalid measurements and allowances", () => {
  assert.throws(() => calculateRoof({ footprint: 0, pitchRise: 6, wastePercent: 10 }), RangeError);
  assert.throws(() => calculateRoof({ footprint: 1000, pitchRise: 13, wastePercent: 10 }), RangeError);
  assert.throws(() => calculateRoof({ footprint: 1000, pitchRise: 6, wastePercent: 31 }), RangeError);
  assert.throws(() => calculateRoof({ footprint: NaN, pitchRise: 6, wastePercent: 10 }), TypeError);
});
