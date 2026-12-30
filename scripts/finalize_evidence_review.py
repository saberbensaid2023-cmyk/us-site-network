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
                if not isinstance(capture, dict) or not isinstance(capture.get("sha256"), str) or len(capture["sha256"]) != 64:
                    errors.append(f"{cp}: Google SERP claim requires a private SHA-256 capture manifest")
                elif not isinstance(capture.get("relative_path"), str) or capture["relative_path"].startswith("/") or ".." in capture["relative_path"].split("/"):
                    errors.append(f"{cp}: SERP capture path must be safe and relative")
            elif "serp_capture" in citation:
                errors.append(f"{cp}: SERP capture manifest is only valid for Google SERP evidence")
            if citation.get("future_access_date_flag"):
                errors.append(f"{cp}: access date is in the future")
    return errors


def verify_capture_files(report: dict, capture_root: Path | None) -> list[str]:
    """Verify every referenced private SERP capture exists and matches its SHA-256."""
    errors = []
    has_serp = any(
        isinstance(citation, dict) and citation.get("evidence_role") == "google_serp"
        for source in report.get("sources", []) if isinstance(source, dict)
        for citation in source.get("citations", []) if isinstance(source.get("citations"), list)
    ) if isinstance(report, dict) else False
    if has_serp and capture_root is None:
        return ["--capture-root is required when the review contains Google SERP evidence"]
    if not has_serp:
        return errors
    root = capture_root.expanduser().resolve()
    for source_index, source in enumerate(report.get("sources", [])):
        if not isinstance(source, dict):
            continue
        for citation_index, citation in enumerate(source.get("citations", [])):
            if not isinstance(citation, dict) or citation.get("evidence_role") != "google_serp":
                continue
            capture = citation.get("serp_capture")
            if not isinstance(capture, dict):
                continue
            relative = capture.get("relative_path")
            prefix = f"sources[{source_index}].citations[{citation_index}]"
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
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            if digest != capture.get("sha256"):
                errors.append(f"{prefix}: capture SHA-256 does not match the archived file")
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
