#!/usr/bin/env python3
"""Fail closed unless every source and every linked claim has an approved human review."""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import date
from pathlib import Path


REQUIRED_SOURCE_CHECKS = (
    "page_reachable_and_correct_destination",
    "page_content_supports_each_linked_claim",
    "publication_or_data_date_checked",
    "us_market_relevance_confirmed",
    "source_type_confirmed",
)


def review_errors(report: dict) -> list[str]:
    errors = []
    if not isinstance(report, dict) or not isinstance(report.get("sources"), list):
        return ["review report must contain a sources array"]
    if not report["sources"]:
        errors.append("at least one source must be reviewed")
    for index, source in enumerate(report["sources"]):
        prefix = f"sources[{index}]"
        if not isinstance(source, dict):
            errors.append(f"{prefix}: source entry must be an object")
            continue
        if source.get("review_status") != "approved" or source.get("review_decision") != "approved":
            errors.append(f"{prefix}: source review is not approved")
        if not isinstance(source.get("reviewer"), str) or not source["reviewer"].strip():
            errors.append(f"{prefix}: reviewer is required")
        try:
            reviewed_on = date.fromisoformat(source.get("reviewed_on", ""))
            if reviewed_on > date.today():
                errors.append(f"{prefix}: reviewed_on cannot be in the future")
        except (TypeError, ValueError):
            reviewed_on = None
            errors.append(f"{prefix}: reviewed_on must be YYYY-MM-DD")
        if not isinstance(source.get("url"), str) or not source["url"].startswith(("http://", "https://")):
            errors.append(f"{prefix}: a valid HTTP(S) source URL is required")
        if not isinstance(source.get("review_rationale"), str) or len(source["review_rationale"].strip()) < 20:
            errors.append(f"{prefix}: review_rationale must contain at least 20 characters")
        checks = source.get("review_checks", {})
        if not isinstance(checks, dict):
            checks = {}
            errors.append(f"{prefix}: review_checks must be an object")
        for key in REQUIRED_SOURCE_CHECKS:
            if checks.get(key) != "pass":
                errors.append(f"{prefix}: review check {key} must be pass")
        citations = source.get("citations")
        if not isinstance(citations, list) or not citations:
            errors.append(f"{prefix}: at least one linked claim is required")
            continue
        has_serp_claim = any(isinstance(item, dict) and item.get("evidence_role") == "google_serp" for item in citations)
        expected_serp_review = "pass" if has_serp_claim else "not_applicable"
        if checks.get("google_serp_claim_verified_if_applicable") != expected_serp_review:
            errors.append(f"{prefix}: Google SERP review must be {expected_serp_review} based on its citations")
        for c_index, citation in enumerate(citations):
            cp = f"{prefix}.citations[{c_index}]"
            if not isinstance(citation, dict):
                errors.append(f"{cp}: citation must be an object")
                continue
            if not all(isinstance(citation.get(key), str) and citation[key].strip() for key in ("agent_id", "project_id", "claim", "evidence_role", "collection_method")):
                errors.append(f"{cp}: agent_id, project_id, claim, evidence_role, and collection_method are required")
            if citation.get("claim_review_status") != "approved":
                errors.append(f"{cp}: claim_review_status must be approved")
            if citation.get("us_market_relevance_status") != "pass":
                errors.append(f"{cp}: us_market_relevance_status must be pass")
            if citation.get("evidence_role") == "google_serp":
                capture = citation.get("serp_capture")
                if not isinstance(capture, dict):
                    errors.append(f"{cp}: Google SERP claim requires a private SHA-256 capture manifest")
                else:
                    digest = capture.get("sha256")
                    if not isinstance(digest, str) or len(digest) != 64 or any(ch not in "0123456789abcdef" for ch in digest):
                        errors.append(f"{cp}: SERP capture SHA-256 must be 64 lowercase hexadecimal characters")
                    relative = capture.get("relative_path")
                    if not isinstance(relative, str) or not relative.strip() or Path(relative).is_absolute() or ".." in Path(relative).parts:
                        errors.append(f"{cp}: SERP capture path must be safe and relative")
                    if capture.get("capture_method") != "manual_browser_screenshot" or capture.get("media_type") not in {"image/png", "image/jpeg", "application/pdf"}:
                        errors.append(f"{cp}: SERP capture method or media type is unsupported")
                    try:
                        from datetime import datetime
                        stamp = datetime.fromisoformat(capture.get("captured_at_utc", "").replace("Z", "+00:00"))
                        if stamp.tzinfo is None:
                            raise ValueError()
                    except (TypeError, ValueError):
                        errors.append(f"{cp}: captured_at_utc must be ISO-8601 with timezone")
            elif "serp_capture" in citation:
                errors.append(f"{cp}: SERP capture manifest is only valid for Google SERP evidence")
            if citation.get("future_access_date_flag"):
                errors.append(f"{cp}: access date is in the future")
    return errors


def verify_capture_files(report: dict, capture_root: Path | None) -> list[str]:
    """Verify every referenced private SERP capture exists and matches its SHA-256."""
    errors = []
    serp_items = []
    if isinstance(report, dict) and isinstance(report.get("sources"), list):
        for source_index, source in enumerate(report["sources"]):
            if not isinstance(source, dict) or not isinstance(source.get("citations"), list):
                continue
            for citation_index, citation in enumerate(source["citations"]):
                if isinstance(citation, dict) and citation.get("evidence_role") == "google_serp":
                    serp_items.append((source_index, citation_index, citation))
    if serp_items and capture_root is None:
        return ["--capture-root is required when the review contains Google SERP evidence"]
    if not serp_items:
        return errors
    root = capture_root.expanduser().resolve()
    for source_index, citation_index, citation in serp_items:
        capture = citation.get("serp_capture")
        prefix = f"sources[{source_index}].citations[{citation_index}]"
        if not isinstance(capture, dict):
            errors.append(f"{prefix}: private capture manifest is missing")
            continue
        relative = capture.get("relative_path")
        if not isinstance(relative, str) or not relative.strip() or Path(relative).is_absolute() or ".." in Path(relative).parts:
            errors.append(f"{prefix}: unsafe capture path")
            continue
        path = (root / relative).resolve()
        if root not in path.parents:
            errors.append(f"{prefix}: capture path escapes capture root")
            continue
        if not path.is_file():
            errors.append(f"{prefix}: capture file is missing: {relative}")
            continue
        if path.stat().st_size <= 0 or path.stat().st_size > 25 * 1024 * 1024:
            errors.append(f"{prefix}: capture file must be between 1 byte and 25 MiB")
            continue
        payload = path.read_bytes()
        digest = hashlib.sha256(payload).hexdigest()
        if digest != capture.get("sha256"):
            errors.append(f"{prefix}: capture SHA-256 does not match the archived file")
            continue
        media_type = capture.get("media_type")
        signatures = {"image/png": b"\\x89PNG\\r\\n\\x1a\\n", "image/jpeg": b"\\xff\\xd8\\xff", "application/pdf": b"%PDF-"}
        if media_type not in signatures or not payload.startswith(signatures[media_type]):
            errors.append(f"{prefix}: capture file signature does not match its declared media type")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Human-edited evidence review JSON")
    parser.add_argument("--output", type=Path, help="Write approved evidence JSON here")
    parser.add_argument("--capture-root", type=Path, help="Private local SERP capture archive root; required if SERP claims exist")
    args = parser.parse_args()
    try:
        report = json.loads(args.input.read_text(encoding="utf-8"))
        errors = review_errors(report) + verify_capture_files(report, args.capture_root)
        if errors:
            raise ValueError("Evidence review is not approved:\n" + "\n".join(errors))
        approved = {
            "review_status": "human_review_approved",
            "source_count": len(report["sources"]),
            "sources": report["sources"],
            "warning": "Human review approval records reviewer decisions; it is not a guarantee of commercial success or future ranking.",
        }
        rendered = json.dumps(approved, ensure_ascii=False, indent=2) + "\n"
        if args.output:
            args.output.write_text(rendered, encoding="utf-8")
        else:
            print(rendered, end="")
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
