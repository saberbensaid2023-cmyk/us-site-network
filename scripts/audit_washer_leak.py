#!/usr/bin/env python3
"""Dependency-free static audit for Washer Leak Help pages.

Inspired by the crawl-and-report workflow used by SiteAudit. This checks the
local site source in CI; it does not claim to measure browser performance or
Core Web Vitals.
"""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
import sys

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "sites" / "washer-leak"


class PageAudit(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title_depth = 0
        self.title = []
        self.h1_depth = 0
        self.h1_count = 0
        self.lang = None
        self.description = False
        self.viewport = False
        self.canonical = False
        self.favicon = False
        self.ids = set()
        self.duplicate_ids = []
        self.links = []
        self.images_without_alt = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "html":
            self.lang = attrs.get("lang")
        elif tag == "title":
            self.title_depth += 1
        elif tag == "h1":
            self.h1_depth += 1
            self.h1_count += 1
        elif tag == "meta":
            name = (attrs.get("name") or "").lower()
            if name == "description" and attrs.get("content", "").strip():
                self.description = True
            if name == "viewport" and attrs.get("content", "").strip():
                self.viewport = True
        elif tag == "link":
            rel = (attrs.get("rel") or "").lower()
            if rel == "canonical":
                self.canonical = bool(attrs.get("href"))
            if rel == "icon" and attrs.get("href"):
                self.favicon = True
        elif tag == "a" and attrs.get("href"):
            self.links.append(attrs["href"])
        elif tag == "img" and "alt" not in attrs:
            self.images_without_alt.append(attrs.get("src", "(image without src)"))

        element_id = attrs.get("id")
        if element_id:
            if element_id in self.ids:
                self.duplicate_ids.append(element_id)
            self.ids.add(element_id)

    def handle_endtag(self, tag):
        if tag == "title" and self.title_depth:
            self.title_depth -= 1
        elif tag == "h1" and self.h1_depth:
            self.h1_depth -= 1

    def handle_data(self, data):
        if self.title_depth:
            self.title.append(data)


def audit_page(path, all_pages):
    parser = PageAudit()
    parser.feed(path.read_text(encoding="utf-8"))
    errors = []
    warnings = []
    title = " ".join("".join(parser.title).split())
    if not title:
        errors.append("missing page title")
    if parser.h1_count != 1:
        errors.append(f"expected exactly one H1, found {parser.h1_count}")
    if not parser.lang:
        errors.append("missing html lang attribute")
    if not parser.description:
        errors.append("missing meta description")
    if not parser.viewport:
        errors.append("missing viewport meta")
    if not parser.canonical:
        errors.append("missing canonical link")
    if not parser.favicon:
        errors.append("missing favicon link")
    if parser.duplicate_ids:
        errors.append("duplicate IDs: " + ", ".join(sorted(set(parser.duplicate_ids))))
    if parser.images_without_alt:
        errors.append("images missing alt: " + ", ".join(parser.images_without_alt))

    for href in parser.links:
        parsed = urlsplit(href)
        if parsed.scheme or parsed.netloc or href.startswith(("#", "mailto:", "tel:", "javascript:", "data:")):
            continue
        target_path = unquote(parsed.path)
        if not target_path:
            target = path
        elif target_path.startswith("/"):
            target = SITE / target_path.lstrip("/")
        else:
            target = (path.parent / target_path).resolve()
        if target.is_dir():
            target = target / "index.html"
        if not target.is_file():
            errors.append(f"broken internal link: {href}")
            continue
        if parsed.fragment:
            target_parser = all_pages.get(target)
            if target_parser is None:
                target_parser = PageAudit()
                target_parser.feed(target.read_text(encoding="utf-8"))
                all_pages[target] = target_parser
            if unquote(parsed.fragment) not in target_parser.ids:
                errors.append(f"missing link target: {href}")

    return title, errors, warnings


def main():
    pages = sorted(page for page in SITE.glob("*.html") if not page.name.startswith("yandex_"))
    if not pages:
        print("ERROR: no HTML pages found", file=sys.stderr)
        return 1

    parsed_pages = {}
    failures = 0
    for page in pages:
        title, errors, _ = audit_page(page, parsed_pages)
        if errors:
            failures += len(errors)
            print(f"FAIL {page.name} — {title or 'untitled'}")
            for error in errors:
                print(f"  - {error}")
        else:
            print(f"PASS {page.name} — {title}")

    print(f"\nAudited {len(pages)} pages; {failures} errors.")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
