from html.parser import HTMLParser
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "sites" / "washer-leak"
ARTICLES = [
    "washer-leaking-from-bottom.html",
    "washer-leaking-during-spin-cycle.html",
    "washer-leaking-during-drain-cycle.html",
    "detergent-drawer-leaking.html",
    "washer-leaking-when-not-in-use.html",
    "washer-leaking-from-door.html",
    "washer-leaking-from-hose.html",
    "washer-leaking-during-fill-cycle.html",
    "washer-drain-overflow-vs-washer-leak.html",
    "top-load-washer-leaking.html",
    "repair-or-replace-leaking-washer.html",
]


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.title_text = False
        self.h1_depth = 0
        self.h1_count = 0
        self.title = []
        self.h1 = []
        self.text = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "a":
            href = attrs.get("href")
            if href:
                self.links.append(href)
        if tag == "title":
            self.title_text = True
        if tag == "h1":
            self.h1_depth += 1
            self.h1_count += 1

    def handle_endtag(self, tag):
        if tag == "title":
            self.title_text = False
        if tag == "h1" and self.h1_depth:
            self.h1_depth -= 1

    def handle_data(self, data):
        self.text.append(data)
        if self.title_text:
            self.title.append(data)
        if self.h1_depth:
            self.h1.append(data)


class WasherLeakContentTests(unittest.TestCase):
    def parse(self, path):
        parser = PageParser()
        parser.feed(path.read_text(encoding="utf-8"))
        return parser

    def test_all_articles_show_the_named_author_and_person_schema(self):
        for filename in ARTICLES:
            html = (SITE / filename).read_text(encoding="utf-8")
            self.assertIn('class="byline"', html, filename)
            self.assertIn('>Mr. Fouda</a>', html, filename)
            match = re.search(r'<script type="application/ld\+json">(.*?)</script>', html)
            self.assertIsNotNone(match, filename)
            schema = __import__("json").loads(match.group(1))
            self.assertEqual(schema.get("author", {}).get("@type"), "Person", filename)
            self.assertEqual(schema.get("author", {}).get("name"), "Mr. Fouda", filename)
            self.assertEqual(schema.get("author", {}).get("url"), "https://washerleakhelp.com/about.html", filename)

    def test_faq_has_compact_jump_navigation_to_all_sections(self):
        html = (SITE / "faq.html").read_text(encoding="utf-8")
        self.assertIn('<nav class="faq-jump" aria-label="Jump to FAQ section">', html)
        for section in ("where", "when", "next"):
            self.assertIn(f'href="#{section}"', html)
            self.assertIn(f'id="{section}"', html)

    def test_all_article_files_have_unique_titles_and_one_clear_h1(self):
        titles = []
        for filename in ARTICLES:
            path = SITE / filename
            self.assertTrue(path.is_file(), filename)
            html = path.read_text(encoding="utf-8")
            parser = self.parse(path)
            title = "".join(parser.title).strip()
            h1 = "".join(parser.h1).strip()
            self.assertTrue(title, filename)
            self.assertTrue(h1, filename)
            self.assertEqual(parser.h1_count, 1, filename)
            self.assertIn('lang="en-US"', html)
            self.assertRegex(html, r'<meta name="description" content="[^"]{70,}"')
            self.assertIn('rel="stylesheet" href="article.css"', html)
            self.assertRegex(html, re.compile(r"(?:Manufacturer )?references?:", re.IGNORECASE))
            titles.append(title)
        self.assertEqual(len(titles), len(set(titles)))

    def test_every_article_has_consistent_navigation_to_site_sections(self):
        for filename in ARTICLES:
            html = (SITE / filename).read_text(encoding="utf-8")
            self.assertIn('href="./index.html"', html, filename)
            self.assertIn('<nav class="article-nav" aria-label="Main navigation">', html, filename)
            for href in ('./index.html#guides', './faq.html', './about.html'):
                self.assertIn(f'href="{href}"', html, filename)

    def test_internal_article_links_resolve(self):
        for path in [SITE / "index.html", SITE / "faq.html", SITE / "about.html", SITE / "privacy.html", SITE / "terms.html", SITE / "disclosure.html"] + [SITE / name for name in ARTICLES]:
            parser = self.parse(path)
            for href in parser.links:
                if href.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                target = (path.parent / href.split("#", 1)[0]).resolve()
                if target.is_dir():
                    target = target / "index.html"
                self.assertTrue(target.is_file(), f"{path.name} -> {href}")

    def test_homepage_links_to_every_initial_guide(self):
        html = (SITE / "index.html").read_text(encoding="utf-8")
        for filename in ARTICLES:
            self.assertIn(f'href="{filename}"', html)

    def test_articles_include_safety_and_model_specific_caveats(self):
        for filename in ARTICLES:
            html = (SITE / filename).read_text(encoding="utf-8").lower()
            self.assertIn("safety", html, filename)
            self.assertIn("manual", html, filename)
            professional_help_terms = ("technician", "qualified help", "arrange service", "qualified service")
            self.assertTrue(
                any(term in html for term in professional_help_terms),
                f"{filename}: missing a clear professional-help escalation path",
            )
            self.assertIn("do not", html, filename)
            self.assertIn("https://", html, filename)

    def test_articles_are_not_thin_or_unreferenced(self):
        for filename in ARTICLES:
            html = (SITE / filename).read_text(encoding="utf-8")
            visible_text = re.sub(r"<[^>]+>", " ", html)
            words = re.findall(r"\b[\w'-]+\b", visible_text)
            self.assertGreaterEqual(len(words), 450, filename)
            parser = self.parse(SITE / filename)
            external_sources = [
                href for href in parser.links
                if href.startswith("https://")
            ]
            self.assertGreaterEqual(len(external_sources), 2, filename)

    def test_seo_metadata_canonicals_and_crawl_files(self):
        base = "https://washerleakhelp.com"
        pages = [("index.html", "/")] + [(name, f"/{name}") for name in ARTICLES] + [("faq.html", "/faq.html"), ("about.html", "/about.html"), ("privacy.html", "/privacy.html"), ("terms.html", "/terms.html"), ("disclosure.html", "/disclosure.html"), ("contact.html", "/contact.html")]
        for filename, suffix in pages:
            html = (SITE / filename).read_text(encoding="utf-8")
            self.assertIn(f'<link rel="canonical" href="{base}{suffix}">', html)
            self.assertIn('name="robots" content="index,follow,max-image-preview:large"', html)
            self.assertIn('property="og:title"', html)
            self.assertIn('type="application/ld+json"', html)
        sitemap = (SITE / "sitemap.xml").read_text(encoding="utf-8")
        self.assertIn("<urlset", sitemap)
        self.assertEqual(sitemap.count("<url>"), 18)
        robots = (SITE / "robots.txt").read_text(encoding="utf-8")
        self.assertIn(f"Sitemap: {base}/sitemap.xml", robots)

    def test_drain_guides_use_verified_official_lg_sources(self):
        drain = (SITE / "washer-leaking-during-drain-cycle.html").read_text(encoding="utf-8")
        overflow = (SITE / "washer-drain-overflow-vs-washer-leak.html").read_text(encoding="utf-8")
        spin = (SITE / "washer-leaking-during-spin-cycle.html").read_text(encoding="utf-8")
        dispenser = (SITE / "detergent-drawer-leaking.html").read_text(encoding="utf-8")
        drain_cycle_url = "https://www.lg.com/us/support/help-library/lg-front-load-washer-leaks-during-drain-cycle-CT10000011-20154713270704"
        drain_outlet_url = "https://www.lg.com/us/support/help-library/lg-front-load-washer-leak-water-leaks-from-the-drain-outlet-and-drain-hose-during-drainage--20154720367515"
        dispenser_url = "https://www.lg.com/us/support/help-library/lg-front-load-washing-machine-troubleshooting-leaks-CT10000010-20155092730089"
        self.assertIn(drain_cycle_url, drain)
        self.assertIn(drain_outlet_url, drain)
        self.assertIn(drain_cycle_url, overflow)
        self.assertIn("https://www.lg.com/us/support/help-library/leaking-washing-machine-troubleshooting-guide-CT10000012-20150295652820", spin)
        self.assertNotIn(drain_cycle_url, spin)
        self.assertIn(dispenser_url, dispenser)

    def test_no_placeholder_or_unapproved_affiliate_links(self):
        for path in [SITE / "index.html"] + [SITE / name for name in ARTICLES]:
            html = path.read_text(encoding="utf-8").lower()
            self.assertNotIn("example.invalid", html)
            self.assertNotIn("appliancepartspros.com/aff", html)
            self.assertNotIn("highway61parts.com", html)


if __name__ == "__main__":
    unittest.main()
