const assert = require("node:assert/strict");
const fs = require("node:fs");
const { spawn } = require("node:child_process");
const path = require("node:path");
const { chromium } = require("playwright");

const root = path.resolve(__dirname, "..");
const site = path.join(root, "sites", "washer-leak");
const axePath = require.resolve("axe-core/axe.min.js");
const server = spawn("python", ["-m", "http.server", "4173", "--bind", "127.0.0.1", "--directory", site], {
  cwd: root,
  stdio: "ignore"
});

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

async function waitForServer() {
  for (let attempt = 0; attempt < 40; attempt += 1) {
    try {
      const response = await fetch("http://127.0.0.1:4173/");
      if (response.ok) return;
    } catch {}
    await sleep(250);
  }
  throw new Error("Local site server did not become ready.");
}

async function auditAccessibility(page, label) {
  await page.addScriptTag({ path: axePath });
  const result = await page.evaluate(async () => window.axe.run(document, {
    runOnly: { type: "tag", values: ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"] }
  }));
  const serious = result.violations.filter((item) => ["critical", "serious"].includes(item.impact));
  if (serious.length) {
    const details = serious.map((item) => item.id + ": " + item.nodes.map((node) => node.target.join(", ")).join("; ")).join("\\n");
    throw new Error(label + " has serious accessibility violations:\\n" + details);
  }
  console.log("Accessibility " + label + ": " + result.violations.length + " total violations; none critical/serious.");
}

(async () => {
  let browser;
  try {
    await waitForServer();
    browser = await chromium.launch({ headless: true });
    const page = await browser.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 1 });
    await page.goto("http://127.0.0.1:4173/", { waitUntil: "networkidle" });
    assert.match(await page.title(), /Washer Leak Help/i);
    const guideSearch = page.locator("#guide-search");
    assert.equal(await guideSearch.isVisible(), true);
    assert.equal(await page.locator(".guide-card:visible").count(), 11);
    await guideSearch.fill("detergent drawer");
    assert.equal(await page.locator(".guide-card:visible").count(), 1);
    assert.match(await page.locator("#guide-search-status").innerText(), /1 of 11 guides/);
    await guideSearch.fill("zz-no-match");
    assert.equal(await page.locator(".guide-card:visible").count(), 0);
    assert.match(await page.locator("#guide-search-status").innerText(), /No guides match/);
    await guideSearch.fill("");
    assert.equal(await page.locator(".guide-card:visible").count(), 11);
    console.log("Guide library search: PASS (match, no-match, and reset).");
    assert.equal(await page.locator("#timing-step").isVisible(), false);
    assert.equal(await page.locator(".step-next").isDisabled(), true);
    assert.equal(await page.locator('[role="progressbar"]').getAttribute("aria-valuenow"), "1");

    // Native mobile navigation must be reachable and operable without a pointer.
    const menuSummary = page.locator(".mobile-menu summary");
    await menuSummary.focus();
    assert.equal(await menuSummary.evaluate((node) => node === document.activeElement), true);
    await page.keyboard.press("Enter");
    assert.equal(await page.locator(".mobile-menu").getAttribute("open"), "");
    assert.equal(await page.getByRole("link", { name: "Leak guides" }).isVisible(), true);
    await page.keyboard.press("Enter");
    assert.equal(await page.locator(".mobile-menu").getAttribute("open"), null);
    console.log("Keyboard mobile-menu interaction: PASS.");

    await page.locator('input[name="location"][value="front"]').check();
    assert.equal(await page.locator(".step-next").isDisabled(), true, "Washer type must be selected before continuing.");
    await page.locator('input[name="washerType"][value="top_load"]').check();
    assert.equal(await page.locator(".step-next").isDisabled(), false);
    await page.locator(".step-next").click();
    assert.equal(await page.locator("#location-step").isVisible(), false);
    assert.equal(await page.locator("#timing-step").isVisible(), true);
    assert.equal(await page.locator('[role="progressbar"]').getAttribute("aria-valuenow"), "2");

    await page.locator(".step-back").click();
    assert.equal(await page.locator("#location-step").isVisible(), true);
    assert.equal(await page.locator("#timing-step").isVisible(), false);
    await page.locator(".step-next").click();
    await page.locator('input[name="timing"][value="drain"]').check();
    assert.equal(await page.locator("#drain-source-step").isVisible(), false);
    await page.locator(".step-next").click();
    assert.equal(await page.locator("#drain-source-step").isVisible(), true);
    assert.equal(await page.locator('[role="progressbar"]').getAttribute("aria-valuemax"), "3");
    await page.locator('input[name="drainSource"][value="standpipe"]').check();
    await page.locator('#diagnostic-form button[type="submit"]').click();
    assert.match(await page.locator("#result-title").innerText(), /household drain/i);
    assert.equal(await page.locator("#result-guides").isVisible(), true);
    assert.equal(await page.locator("#result-guide-links a[href=\"washer-drain-overflow-vs-washer-leak.html\"]").isVisible(), true, "Diagnostic result must link to the matching drain guide.");
    assert.equal(await page.locator("#result").isVisible(), true);
    assert.notEqual((await page.locator("#result-title").innerText()).trim(), "");
    assert.equal(await page.locator("#copy-report").isVisible(), true);
    assert.equal(await page.locator("#print-report").isVisible(), true);
    await page.locator("#reset-button").click();
    assert.equal(await page.locator("#result").isVisible(), false);
    assert.equal(await page.locator('[role="progressbar"]').getAttribute("aria-valuenow"), "1");
    assert.equal(await page.locator(".step-next").isDisabled(), true);
    await page.locator('input[name="location"][value="front"]').check();
    await page.locator('input[name="washerType"][value="top_load"]').check();
    await page.locator(".step-next").click();
    await page.locator('input[name="timing"][value="wash"]').check();
    await page.locator(".step-next").click();
    assert.match(await page.locator("#result-title").innerText(), /top-load washer/i);
    assert.match(await page.locator("#result-summary").innerText(), /do not have the front-door boot seal/i);
    assert.equal(await page.locator("#result-guide-links a[href=\"top-load-washer-leaking.html\"]").isVisible(), true, "Top-load diagnostic must link to the top-load guide.");
    await page.locator("#reset-button").click();
    await page.locator('input[name="location"][value="back"]').check();
    await page.locator('input[name="washerType"][value="front_load"]').check();
    await page.locator(".step-next").click();
    await page.locator('input[name="timing"][value="off"]').check();
    await page.locator(".step-next").click();
    assert.match(await page.locator("#result-title").innerText(), /constant-supply leak/i);
    assert.equal(await page.locator('#result-guide-links a[href="washer-leaking-when-not-in-use.html"]').isVisible(), true, "An idle leak must link to the when-not-in-use guide.");
    assert.equal(await page.locator('#result-guide-links a[href="detergent-drawer-leaking.html"]').count(), 0, "An idle leak must not show an unrelated detergent-drawer guide.");
    await page.locator("#reset-button").click();
    console.log("Mobile diagnostic flow: PASS (location, washer type, timing, result, report controls, reset, and idle-leak guide).");

    // Cover the specific under-washer / during-spin route requested for manual review.
    await page.locator('input[name="location"][value="under"]').check();
    await page.locator(".step-next").click();
    await page.locator('input[name="timing"][value="spin"]').check();
    await page.locator(".step-next").click();
    assert.equal(await page.locator("#result").isVisible(), true);
    assert.match(await page.locator("#result-title").innerText(), /leak during spin/i);
    assert.match(await page.locator("#result-summary").innerText(), /under the washer during spin/i);
    assert.equal(await page.locator("#copy-report").isVisible(), true);
    assert.equal(await page.locator("#print-report").isVisible(), true);

    await page.context().grantPermissions(["clipboard-read", "clipboard-write"]);
    await page.locator("#copy-report").click();
    await page.waitForFunction(() => /Summary copied/.test(document.querySelector("#copy-report-status")?.textContent || ""));
    const copiedReport = await page.evaluate(() => navigator.clipboard.readText());
    assert.match(copiedReport, /First noticed: Under the washer/);
    assert.match(copiedReport, /Timing: During spin/);
    assert.match(copiedReport, /WASHER LEAK OBSERVATION/);
    console.log("Under-washer / during-spin result and technician-copy flow: PASS.");

    await page.locator("#reset-button").click();
    assert.equal(await page.locator("#result").isVisible(), false);

    const htmlPages = fs.readdirSync(site).filter((file) => file.endsWith(".html") && !file.startsWith("yandex_")).sort();
    assert.equal(htmlPages.length, 19, "Expected all eighteen indexable pages and the branded 404 page to be covered.");
    assert.ok(htmlPages.includes("contact.html"), "Dedicated contact page must be included in the browser audit.");
    assert.ok(htmlPages.includes("404.html"), "Branded 404 page must be included in the browser audit.");
    assert.ok(htmlPages.includes("top-load-washer-leaking.html"), "Top-load washer guide must be included in the browser audit.");
    assert.ok(htmlPages.includes("repair-or-replace-leaking-washer.html"), "Repair-or-replace guide must be included in the browser audit.");

    for (const viewport of [
      { name: "mobile", width: 390, height: 844 },
      { name: "desktop", width: 1365, height: 900 }
    ]) {
      await page.setViewportSize({ width: viewport.width, height: viewport.height });
      for (const file of htmlPages) {
        const url = "http://127.0.0.1:4173/" + file;
        await page.goto(url, { waitUntil: "networkidle" });
        assert.ok((await page.title()).length > 10, file + " title missing.");
        const localLinks = await page.locator("a[href]").evaluateAll((anchors) => anchors
          .map((anchor) => anchor.getAttribute("href"))
          .filter((href) => href && !href.startsWith("#") && !/^(?:https?:|mailto:|tel:|javascript:)/i.test(href)));
        const brokenLocalLinks = localLinks.filter((href) => {
          const target = new URL(href, "http://127.0.0.1:4173/" + file);
          if (target.origin !== "http://127.0.0.1:4173") return false;
          let relativePath = decodeURIComponent(target.pathname.startsWith("/") ? target.pathname.slice(1) : target.pathname);
          if (!relativePath || relativePath.endsWith("/")) relativePath += "index.html";
          return !fs.existsSync(path.join(site, relativePath));
        });
        assert.deepEqual(brokenLocalLinks, [], file + " has broken local links.");
        const overflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth);
        assert.equal(overflow, false, viewport.name + " horizontal overflow on " + file);
        await auditAccessibility(page, viewport.name + " " + file);
      }
    }
    console.log("Responsive and accessibility audit: PASS (all " + htmlPages.length + " pages at mobile and desktop widths).");
    console.log("Browser audit completed successfully.");
  } catch (error) {
    console.error(error);
    process.exitCode = 1;
  } finally {
    if (browser) await browser.close();
    server.kill();
  }
})();
