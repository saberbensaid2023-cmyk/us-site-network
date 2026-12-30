#!/usr/bin/env python3
"""Register a manually captured US Google SERP screenshot in a private local archive.

This tool does not open Google, scrape search results, or upload screenshots.
It copies a user-created screenshot/PDF into a local evidence directory and
prints the hash manifest to attach to the corresponding ballot evidence record.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

MAX_BYTES = 25 * 1024 * 1024
FORMATS = {
    ".png": ("image/png", b"\x89PNG\r\n\x1a\n"),
    ".jpg": ("image/jpeg", b"\xff\xd8\xff"),
    ".jpeg": ("image/jpeg", b"\xff\xd8\xff"),
    ".pdf": ("application/pdf", b"%PDF-"),
}


def register_capture(source: Path, capture_root: Path, query: str, position: int,
                     result_url: str, observed_on: str, captured_at_utc: str | None = None) -> dict:
    source = source.expanduser().resolve()
    root = capture_root.expanduser().resolve()
    if not source.is_file():
        raise ValueError("capture file does not exist")
    if not query.strip():
        raise ValueError("exact Google query is required")
    if isinstance(position, bool) or not 1 <= position <= 10:
        raise ValueError("organic result position must be from 1 to 10")
    parsed = urlparse(result_url)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise ValueError("result URL must be a valid HTTP(S) URL")
    try:
        date.fromisoformat(observed_on)
    except ValueError as exc:
        raise ValueError("observed_on must be YYYY-MM-DD") from exc
    suffix = source.suffix.lower()
    if suffix not in FORMATS:
        raise ValueError("supported capture formats are PNG, JPEG, and PDF")
    size = source.stat().st_size
    if size <= 0 or size > MAX_BYTES:
        raise ValueError("capture must be between 1 byte and 25 MiB")
    media_type, signature = FORMATS[suffix]
    with source.open("rb") as stream:
        if not stream.read(len(signature)).startswith(signature):
            raise ValueError("file extension does not match PNG/JPEG/PDF file signature")
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    filename = f"{digest[:16]}{suffix}"
    destination_dir = root / "captures"
    destination_dir.mkdir(parents=True, exist_ok=True)
    destination = destination_dir / filename
    if destination.exists():
        if hashlib.sha256(destination.read_bytes()).hexdigest() != digest:
            raise ValueError("capture archive filename collision with different file contents")
    else:
        shutil.copyfile(source, destination)
    captured = captured_at_utc or datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    try:
        parsed_time = datetime.fromisoformat(captured.replace("Z", "+00:00"))
        if parsed_time.tzinfo is None:
            raise ValueError()
    except (AttributeError, ValueError) as exc:
        raise ValueError("captured_at_utc must be an ISO-8601 timestamp with timezone") from exc
    return {
        "url": result_url,
        "accessed_on": observed_on,
        "evidence_kind": "observed",
        "evidence_role": "google_serp",
        "collection_method": "manual_google_check",
        "serp_query": query,
        "serp_position": position,
        "serp_country": "US",
        "serp_language": "en-US",
        "serp_observed_on": observed_on,
        "serp_capture": {
            "sha256": digest,
            "relative_path": f"captures/{filename}",
            "captured_at_utc": captured,
            "capture_method": "manual_browser_screenshot",
            "media_type": media_type,
        },
        "bytes": size,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("capture", type=Path, help="Screenshot or PDF captured manually in a browser")
    parser.add_argument("--capture-root", type=Path, required=True, help="Private local archive directory")
    parser.add_argument("--query", required=True, help="Exact Google query")
    parser.add_argument("--position", type=int, required=True, help="Organic result position, 1–10")
    parser.add_argument("--result-url", required=True, help="Exact ranking page URL")
    parser.add_argument("--observed-on", required=True, help="Observation date YYYY-MM-DD")
    parser.add_argument("--captured-at-utc", help="ISO-8601 timestamp with timezone; defaults to now")
    args = parser.parse_args()
    try:
        result = register_capture(args.capture, args.capture_root, args.query, args.position,
                                  args.result_url, args.observed_on, args.captured_at_utc)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
