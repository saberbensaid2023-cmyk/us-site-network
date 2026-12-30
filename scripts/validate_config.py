#!/usr/bin/env python3
"""Validate the network's JSON configuration and cross-file references."""
from __future__ import annotations

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]


def load_json(relative_path: str):
    path = ROOT / relative_path
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ValueError(f"Missing required file: {relative_path}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON in {relative_path}: {exc}") from exc


def validate() -> list[str]:
    errors: list[str] = []
    network = load_json("config/network.json")
    locales = load_json("config/locales.json")
    registry = load_json("sites/registry.json")
    schema = load_json("schemas/site.schema.json")

    if network.get("schemaVersion") != 1:
        errors.append("config/network.json: unsupported schemaVersion")
    if network.get("network", {}).get("siteLimit", "missing") is not None:
        errors.append("config/network.json: siteLimit must be null (unbounded)")
    if network.get("network", {}).get("localeLimit", "missing") is not None:
        errors.append("config/network.json: localeLimit must be null (unbounded)")

    locale_items = locales.get("locales", [])
    locale_codes = [item.get("code") for item in locale_items]
    if not locale_codes or None in locale_codes:
        errors.append("config/locales.json: every locale needs a code")
    if len(locale_codes) != len(set(locale_codes)):
        errors.append("config/locales.json: locale codes must be unique")

    allowed_directions = {"ltr", "rtl"}
    for item in locale_items:
        if item.get("direction") not in allowed_directions:
            errors.append(f"config/locales.json: invalid direction for {item.get('code')}")

    policy = locales.get("policy", {})
    for code in policy.get("defaultEnabledLocales", []):
        if code not in locale_codes:
            errors.append(f"config/locales.json: unknown default locale {code}")

    sites = registry.get("sites", [])
    site_ids = [site.get("id") for site in sites]
    slugs = [site.get("slug") for site in sites]
    if len(site_ids) != len(set(site_ids)):
        errors.append("sites/registry.json: site IDs must be unique")
    if len(slugs) != len(set(slugs)):
        errors.append("sites/registry.json: site slugs must be unique")

    valid_statuses = {"research", "planned", "building", "staging", "live", "paused", "retired"}
    for site in sites:
        if site.get("status") not in valid_statuses:
            errors.append(f"sites/registry.json: invalid status for {site.get('id')}")
        primary = site.get("primaryLocale")
        enabled = site.get("enabledLocales", [])
        if primary not in locale_codes:
            errors.append(f"sites/registry.json: unknown primary locale {primary} for {site.get('id')}")
        if primary not in enabled:
            errors.append(f"sites/registry.json: primary locale must be enabled for {site.get('id')}")
        for code in enabled:
            if code not in locale_codes:
                errors.append(f"sites/registry.json: unknown enabled locale {code} for {site.get('id')}")
        if site.get("status") == "live" and not site.get("domain"):
            errors.append(f"sites/registry.json: live site {site.get('id')} needs a domain")

    if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        errors.append("schemas/site.schema.json: expected JSON Schema 2020-12")

    return errors


if __name__ == "__main__":
    try:
        problems = validate()
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
    if problems:
        for problem in problems:
            print(f"ERROR: {problem}", file=sys.stderr)
        raise SystemExit(1)
    print("Configuration validation passed.")
