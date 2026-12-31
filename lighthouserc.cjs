module.exports = {
  ci: {
    collect: {
      url: [
        "http://127.0.0.1:4173/",
        "http://127.0.0.1:4173/washer-leaking-from-bottom.html",
        "http://127.0.0.1:4173/washer-leaking-during-spin-cycle.html",
        "http://127.0.0.1:4173/washer-leaking-during-drain-cycle.html",
        "http://127.0.0.1:4173/detergent-drawer-leaking.html",
        "http://127.0.0.1:4173/washer-leaking-when-not-in-use.html",
        "http://127.0.0.1:4173/washer-leaking-from-door.html",
        "http://127.0.0.1:4173/washer-leaking-from-hose.html",
        "http://127.0.0.1:4173/washer-leaking-during-fill-cycle.html",
        "http://127.0.0.1:4173/faq.html",
        "http://127.0.0.1:4173/about.html",
        "http://127.0.0.1:4173/privacy.html",
        "http://127.0.0.1:4173/terms.html",
        "http://127.0.0.1:4173/disclosure.html"
      ],
      startServerCommand: "python3 -u -m http.server 4173 --bind 127.0.0.1 --directory sites/washer-leak",
      startServerReadyPattern: "Serving HTTP",
      numberOfRuns: 1,
      settings: {
        preset: "perf",
        chromeFlags: ["--no-sandbox"],
        onlyCategories: ["performance", "accessibility", "best-practices", "seo"]
      }
    },
    upload: {
      target: "filesystem",
      outputDir: ".lighthouseci"
    }
  }
};
