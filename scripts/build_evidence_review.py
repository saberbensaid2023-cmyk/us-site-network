#!/usr/bin/env python3
"""Build a human-review queue for cited research evidence; does not verify claims."""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

from aggregate_votes import normalize_evidence_url, validate_ballots


def build_review_queue(ballots: list[dict], as_of: date | None = None, stale_after_days: int = 365) -> dict:
    as_of = as_of or date.today()
    if stale_after_days < 1:
        raise ValueError("stale_after_days must be at least 1")
    errors = validate_ballots(ballots)
    if errors:
        raise ValueError("Invalid ballots:\n" + "\n".join(errors))

    sources = defaultdict(list)
    for ballot in ballots:
        for nomination in ballot["nominations"]:
            for record in nomination["evidence"]:
                accessed = date.fromisoformat(record["accessed_on"])
                age_days = (as_of - accessed).days
                normalized = normalize_evidence_url(record["url"])
                claim = {
                    "agent_id": ballot["agent_id"],
                    "project_id": nomination["project_id"],
                    "claim": record["claim"],
                    "source_type": record["source_type"],
                    "evidence_kind": record["evidence_kind"],
                    "evidence_role": record["evidence_role"],
                    "collection_method": record["collection_method"],
                    **{key: (dict(record[key]) if key == "serp_capture" else record[key]) for key in ("serp_query", "serp_position", "serp_country", "serp_language", "serp_observed_on", "serp_capture") if key in record},
                    "accessed_on": record["accessed_on"],
                    "age_days": age_days,
                    "stale_access_flag": age_days > stale_after_days,
                    "future_access_date_flag": age_days < 0,
                    "claim_review_status": "pending",
                    "us_market_relevance_status": "pending",
                    "reviewer_notes": "",
                }
                sources[normalized].append(claim)

    queue = []
    for normalized_url, citations in sorted(sources.items()):
        source_id = hashlib.sha256(normalized_url.encode("utf-8")).hexdigest()[:16]
        host = (urlparse(normalized_url).hostname or "").lower()
        queue.append({
            "source_id": source_id,
            "url": normalized_url,
            "domain": host,
            "citation_count": len(citations),
            "distinct_projects": sorted({item["project_id"] for item in citations}),
            "distinct_agents": sorted({item["agent_id"] for item in citations}),
            "citations": citations,
            "has_google_serp_claim": any(item["evidence_role"] == "google_serp" for item in citations),
            "review_status": "pending",
            "review_checks": {
                "page_reachable_and_correct_destination": "pending",
                "page_content_supports_each_linked_claim": "pending",
                "publication_or_data_date_checked": "pending",
                "us_market_relevance_confirmed": "pending",
                "source_type_confirmed": "pending",
                "google_serp_claim_verified_if_applicable": "pending" if any(item["evidence_role"] == "google_serp" for item in citations) else "not_applicable",
            },
            "review_decision": "pending",
            "reviewer": "",
            "reviewed_on": "",
            "review_rationale": "",
        })

    return {
        "as_of": as_of.isoformat(),
        "source_count": len(queue),
        "citation_count": sum(item["citation_count"] for item in queue),
        "pending_source_reviews": len(queue),
        "stale_access_citations": sum(
            1 for item in queue for citation in item["citations"] if citation["stale_access_flag"]
        ),
        "future_access_date_citations": sum(
            1 for item in queue for citation in item["citations"] if citation["future_access_date_flag"]
        ),
        "warning": (
            "This is a review queue, not automated fact-checking. URL syntax and access-date metadata "
            "do not prove reachability, claim support, publication freshness, US relevance, or Google SERP "
            "accuracy. A human reviewer must inspect the source and record a decision before the evidence "
            "is treated as verified. Stale access dates are review flags, not proof that the underlying data is stale."
        ),
        "sources": queue,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="JSON array of locked ballots")
    parser.add_argument("--output", type=Path, help="Write review queue JSON here")
    parser.add_argument("--as-of", help="Reference date YYYY-MM-DD (defaults to today)")
    parser.add_argument("--stale-after-days", type=int, default=365)
    args = parser.parse_args()
    try:
        ballots = json.loads(args.input.read_text(encoding="utf-8"))
        if not isinstance(ballots, list):
            raise ValueError("input must be a JSON array")
        as_of = date.fromisoformat(args.as_of) if args.as_of else date.today()
        report = build_review_queue(ballots, as_of, args.stale_after_days)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    rendered = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
