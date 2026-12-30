const test = require("node:test");
const assert = require("node:assert/strict");
const { diagnoseLeak } = require("../sites/washer-leak/app.js");

test("back leak during filling focuses on supply connections", () => {
  const result = diagnoseLeak("back", "fill");
  assert.match(result.title, /water-supply/i);
  assert.ok(result.checks.length >= 3);
});

test("front leak during wash focuses on door and dispenser", () => {
  const result = diagnoseLeak("front", "wash");
  assert.match(result.title, /door and dispenser/i);
});

test("under-machine leak during spin warns against internal repair", () => {
  const result = diagnoseLeak("under", "spin");
  assert.match(result.title, /during spin/i);
  assert.match(result.caution, /Do not tip|Do not/i);
});

test("leak while switched off focuses on pressurized supply", () => {
  const result = diagnoseLeak("back", "off");
  assert.match(result.summary, /while no cycle/i);
  assert.match(result.caution, /electrical/i);
});

test("uncertain answers produce cautious general guidance", () => {
  const result = diagnoseLeak("unknown", "unknown");
  assert.match(result.title, /location and timing/i);
  assert.match(result.caution, /Do not run another cycle/i);
});

test("invalid answers are rejected", () => {
  assert.throws(() => diagnoseLeak("ceiling", "spin"), /valid leak location and timing/);
});
