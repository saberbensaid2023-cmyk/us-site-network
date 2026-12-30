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
]


class LinksParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.title_text = False
        self.title = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            href = dict(attrs).get("href")
            if href:
                self.links.append(href)
        if tag == "title":
            self.title_text = True

    def handle_endtag(self, tag):
        if tag == "title":
            self.title_text = False

    def handle_data(self, data):
        if self.title_text:
            self.title.append(data)


class WasherLeakContentTests(unittest.TestCase):
    def test_all_article_files_exist_and_have_unique_titles(self):
        titles = []
        for filename in ARTICLES:
            path = SITE / filename
            self.assertTrue(path.is_file(), filename)
            html = path.read_text(encoding="utf-8")
            parser = LinksParser()
            parser.feed(html)
            title = "".join(parser.title).strip()
            self.assertTrue(title, filename)
            self.assertIn('lang="en-US"', html)
            self.assertIn('name="description"', html)
            self.assertIn('rel="stylesheet" href="article.css"', html)
            self.assertRegex(html, re.compile(r"(?:Manufacturer )?reference(?:s)?:", re.IGNORECASE))
            titles.append(title)
        self.assertEqual(len(titles), len(set(titles)))

    def test_internal_article_links_resolve(self):
        for path in [SITE / "index.html"] + [SITE / name for name in ARTICLES]:
            parser = LinksParser()
            parser.feed(path.read_text(encoding="utf-8"))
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

    def test_no_placeholder_canonical_or_unapproved_affiliate_links(self):
        for path in [SITE / "index.html"] + [SITE / name for name in ARTICLES]:
            html = path.read_text(encoding="utf-8").lower()
            self.assertNotIn("example.invalid", html)
            self.assertNotIn("appliancepartspros.com/aff", html)
            self.assertNotIn("highway61parts.com", html)
            self.assertNotIn("rel=\"canonical\"", html)


if __name__ == "__main__":
    unittest.main()
