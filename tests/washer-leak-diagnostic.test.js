const test = require("node:test");
const assert = require("node:assert/strict");
const { diagnoseLeak } = require("../sites/washer-leak/app.js");
const fs = require("node:fs");
const path = require("node:path");

test("Lighthouse mobile coverage includes every published washer page", () => {
  const siteDir = path.join(__dirname, "..", "sites", "washer-leak");
  const config = fs.readFileSync(path.join(__dirname, "..", "lighthouserc.cjs"), "utf8");
  const pages = fs.readdirSync(siteDir).filter((file) => file.endsWith(".html") && !file.startsWith("yandex_"));
  const missing = pages.filter((file) => {
    const url = "http://127.0.0.1:4173/" + (file === "index.html" ? "" : file);
    return !config.includes(url);
  });
  assert.deepEqual(missing, [], "Every published HTML page should receive a Lighthouse mobile run.");
});

test("washer leak diagrams include accessible labels, captions, and explanatory keys", () => {
  const siteDir = path.join(__dirname, "..", "sites", "washer-leak");
  const topLoad = fs.readFileSync(path.join(siteDir, "top-load-washer-leaking.html"), "utf8");
  const bottomLeak = fs.readFileSync(path.join(siteDir, "washer-leaking-from-bottom.html"), "utf8");
  for (const html of [topLoad, bottomLeak]) {
    assert.match(html, /<svg[\\s\\S]*?role="img"/);
    assert.match(html, /aria-labelledby="[^"]+-title [^"]+-desc"/);
    assert.match(html, /<title id="[^"]+-title">/);
    assert.match(html, /<desc id="[^"]+-desc">/);
    assert.match(html, /<figcaption id="[^"]+-caption">/);
    assert.match(html, /<ol class="diagram-key">/);
  }
  const styles = fs.readFileSync(path.join(siteDir, "article.css"), "utf8");
  assert.match(styles, /\\.diagnostic-figure svg\\{display:block;width:100%;height:auto/);
  assert.match(styles, /@media\\(max-width:600px\\)\\{\\.diagnostic-figure/);
});

test("back leak during filling focuses on supply connections", () => {
  const result = diagnoseLeak("back", "fill");
  assert.match(result.title, /water-supply/i);
  assert.ok(result.checks.length >= 3);
});

test("front leak during wash focuses on door and dispenser", () => {
  const result = diagnoseLeak("front", "wash");
  assert.match(result.title, /door and dispenser/i);
});

test("top-load washer front leak guidance does not suggest a front-door boot seal", () => {
  const result = diagnoseLeak("front", "wash", undefined, "top_load");
  assert.match(result.title, /top-load washer/i);
  assert.match(result.summary, /do not have the front-door boot seal/i);
  assert.doesNotMatch(result.summary, /front-load door seal is the likely cause/i);
});

test("front-load washer guidance keeps the door seal model-specific", () => {
  const result = diagnoseLeak("front", "wash", undefined, "front_load");
  assert.match(result.summary, /door seal is relevant only on front-load models/i);
});

test("washer type rejects unsupported values", () => {
  assert.throws(() => diagnoseLeak("front", "wash", undefined, "combo"), /valid washer type/i);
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
  assert.match(result.title, /first visible wet spot/i);
  assert.match(result.caution, /Do not run another cycle/i);
});

test("invalid answers are rejected", () => {
  assert.throws(() => diagnoseLeak("ceiling", "spin"), /valid leak location and timing/);
});

test("all 24 valid location and timing combinations return safe guidance", () => {
  const locations = ["front", "back", "under", "unknown"];
  const timings = ["fill", "wash", "spin", "drain", "off", "unknown"];
  for (const location of locations) {
    for (const timing of timings) {
      const result = diagnoseLeak(location, timing);
      assert.equal(typeof result.title, "string");
      assert.ok(result.title.length > 10);
      assert.ok(result.summary.length > 30);
      assert.ok(result.checks.length >= 3);
      assert.ok(result.caution.length > 20);
    }
  }
});

test("general fallback never recommends reproducing a leak", () => {
  const result = diagnoseLeak("front", "drain");
  assert.match(result.summary, /pumped out|drain/i);
  assert.match(result.caution, /Do not run another cycle/i);
});

test("home diagnostic asks for the first observed leak location safely", () => {
  const html = fs.readFileSync(path.join(__dirname, "../sites/washer-leak/index.html"), "utf8");
  assert.match(html, /Where did you first notice water\?/);
  assert.match(html, /not where a puddle spread afterward/i);
  assert.match(html, /Do not move the washer or reach underneath/i);
  assert.match(html, /What type of washer do you have\?/);
  assert.match(html, /name="washerType" value="front_load" required/);
  assert.match(html, /name="washerType" value="top_load"/);
  assert.match(html, /name="washerType" value="unknown"/);
});


test("home diagnostic progressively reveals one question at a time", () => {
  const script = fs.readFileSync(path.join(__dirname, "../sites/washer-leak/app.js"), "utf8");
  const html = fs.readFileSync(path.join(__dirname, "../sites/washer-leak/index.html"), "utf8");
  assert.match(script, /Step 1 of 2/);
  assert.match(script, /Continue to timing/);
  assert.match(script, /timingStep\.hidden = true/);
  assert.match(script, /showStep\(2\)/);
  assert.match(script, /showStep\(1\)/);
  assert.match(html, /id="diagnostic-form"/);
});

test("diagnostic provides a technician-ready observation summary", () => {
  const script = fs.readFileSync(path.join(__dirname, "../sites/washer-leak/app.js"), "utf8");
  assert.match(script, /Copy summary for a technician/);
  assert.match(script, /First noticed:/);
  assert.match(script, /Timing:/);
  assert.match(script, /Washer type:/);
  assert.match(script, /washerTypeLabels/);
  assert.match(script, /not a confirmed diagnosis or parts recommendation/);
  assert.match(script, /navigator\.clipboard\.writeText/);
  assert.match(script, /Clipboard is unavailable|Copy is unavailable/);
});

test("technician summary can be printed or saved as a PDF without an added library", () => {
  const script = fs.readFileSync(path.join(__dirname, "../sites/washer-leak/app.js"), "utf8");
  const styles = fs.readFileSync(path.join(__dirname, "../sites/washer-leak/styles.css"), "utf8");
  assert.match(script, /Print \/ Save as PDF/);
  assert.match(script, /root\.print\(\)/);
  assert.match(styles, /@media print/);
  assert.match(styles, /#result,#result \*/);
  assert.match(script, /printButton\.id = "print-report"/);
  assert.match(styles, /#result button/);
});


test("mobile header keeps secondary site navigation available", () => {
  const html = fs.readFileSync(path.join(__dirname, "../sites/washer-leak/index.html"), "utf8");
  const styles = fs.readFileSync(path.join(__dirname, "../sites/washer-leak/styles.css"), "utf8");
  assert.match(html, /<details class="mobile-menu">[\s\S]*?<summary>Menu/);
  for (const href of ["#how-it-works", "#guides", "faq.html", "about.html"]) {
    assert.ok(html.includes(`href="${href}"`), `Missing mobile navigation link: ${href}`);
  }
  assert.match(styles, /\.mobile-menu\{display:none\}/);
  assert.match(styles, /\.mobile-menu\{display:block;position:relative/);
  assert.match(styles, /\.mobile-menu-panel a:focus-visible/);
});


test("guided diagnostic exposes accessible progress, step relationships, and focus targets", () => {
  const script = fs.readFileSync(path.join(__dirname, "../sites/washer-leak/app.js"), "utf8");
  const html = fs.readFileSync(path.join(__dirname, "../sites/washer-leak/index.html"), "utf8");
  assert.match(script, /setAttribute\("role", "progressbar"\)/);
  assert.match(script, /setAttribute\("aria-valuenow", String\(number\)\)/);
  assert.match(script, /setAttribute\("aria-valuetext", "Step " \+ number \+ " of " \+ max\)/);
  assert.match(script, /setAttribute\("aria-controls", "timing-step"\)/);
  assert.match(script, /resultTitle\.focus\(\)/);
  assert.match(html, /id="location-step" aria-describedby="location-hint"/);
  assert.match(html, /id="timing-step" aria-describedby="timing-hint"/);
  assert.match(html, /id="drain-source-step" aria-describedby="drain-source-hint" hidden disabled/);
  assert.match(html, /aria-labelledby="result-title"/);
});

test("drain-cycle standpipe overflow points toward household plumbing and a plumber", () => {
  const result = diagnoseLeak("back", "drain", "standpipe");
  assert.match(result.title, /household drain/i);
  assert.match(result.summary, /plumbing/i);
  assert.match(result.caution, /qualified plumber/i);
});

test("drain-hose leak is distinguished from a standpipe backup", () => {
  const result = diagnoseLeak("back", "drain", "hose");
  assert.match(result.title, /drain hose/i);
  assert.match(result.caution, /Do not disconnect/i);
});

test("water from the washer during draining recommends appliance inspection, not a guessed part", () => {
  const result = diagnoseLeak("under", "drain", "washer");
  assert.match(result.title, /washing machine/i);
  assert.match(result.summary, /cannot identify/i);
  assert.match(result.caution, /Do not tip/i);
});

test("uncertain drain source remains cautious and rejects invalid follow-up values", () => {
  const result = diagnoseLeak("unknown", "drain", "unknown");
  assert.match(result.title, /not clear/i);
  assert.throws(() => diagnoseLeak("back", "drain", "ceiling"), /valid drain-water location/);
});

test("only drain-cycle answers reveal the third diagnostic question", () => {
  const html = fs.readFileSync(path.join(__dirname, "../sites/washer-leak/index.html"), "utf8");
  const script = fs.readFileSync(path.join(__dirname, "../sites/washer-leak/app.js"), "utf8");
  assert.match(html, /Where did the water come out\?/);
  assert.match(script, /selected\("timing"\)\.value === "drain"/);
  assert.match(script, /Continue to water source/);
  assert.match(script, /form\.requestSubmit\(\)/);
});
