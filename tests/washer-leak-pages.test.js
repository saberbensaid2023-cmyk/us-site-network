const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");

const site = path.join(__dirname, "../sites/washer-leak");
const read = (name) => fs.readFileSync(path.join(site, name), "utf8");

test("About and FAQ pages have unique titles, descriptions, and canonical URLs", () => {
  for (const [file, canonical] of [
    ["about.html", "https://washerleakhelp.com/about.html"],
    ["faq.html", "https://washerleakhelp.com/faq.html"]
  ]) {
    const html = read(file);
    assert.match(html, /<title>[^<]{15,}<\/title>/);
    assert.match(html, /<meta name="description" content="[^"]{80,}">/);
    assert.ok(html.includes(`<link rel="canonical" href="${canonical}">`));
    assert.match(html, /<html lang="en-US">/);
  }
});

test("FAQ page contains distinct useful leak questions and links to all core guides", () => {
  const html = read("faq.html");
  const questions = [...html.matchAll(/<h3>\d+\. ([^<]+)<\/h3>/g)].map((match) => match[1]);
  assert.equal(questions.length, 12);
  assert.match(html, /washer-leaking-from-bottom\.html/);
  assert.match(html, /washer-leaking-during-spin-cycle\.html/);
  assert.match(html, /washer-leaking-during-drain-cycle\.html/);
  assert.match(html, /detergent-drawer-leaking\.html/);
  assert.match(html, /washer-leaking-when-not-in-use\.html/);
  assert.match(html, /Do not deliberately repeat a cycle/i);
});

test("About page is transparent about editorial limits and independence", () => {
  const html = read("about.html");
  assert.match(html, /independent educational website/i);
  assert.match(html, /do not present ourselves as certified appliance technicians/i);
  assert.match(html, /not affiliated with or endorsed by appliance manufacturers/i);
  assert.match(html, /qualified professional/i);
});

test("home page links to About and FAQ and sitemap lists both pages", () => {
  const home = read("index.html");
  const sitemap = read("sitemap.xml");
  assert.match(home, /href="faq\.html"/);
  assert.match(home, /href="about\.html"/);
  assert.match(sitemap, /\/faq\.html/);
  assert.match(sitemap, /\/about\.html/);
});


test("custom domain is configured at the published site root", () => {
  assert.equal(read("CNAME").trim(), "washerleakhelp.com");
  for (const file of ["index.html", "about.html", "faq.html"]) {
    assert.match(read(file), /https:\/\/washerleakhelp\.com\//);
    assert.doesNotMatch(read(file), /saberbensaid2023-cmyk\.github\.io/);
  }
  assert.match(read("sitemap.xml"), /https:\/\/washerleakhelp\.com\//);
  assert.match(read("robots.txt"), /Sitemap: https:\/\/washerleakhelp\.com\/sitemap\.xml/);
});
