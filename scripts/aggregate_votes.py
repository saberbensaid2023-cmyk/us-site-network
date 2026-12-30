#!/usr/bin/env python3
"""Validate and aggregate independent project ballots without inventing votes.

Input: UTF-8 JSON array of ballots. Output: ranked JSON report.
No AI provider is called here; this is the auditable aggregation layer.
"""
from __future__ import annotations

import argparse
import json
import statistics
from datetime import date
import sys
from collections import defaultdict
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

WEIGHTS = {
    "user_pain": 10,
    "demand": 10,
    "rankability": 25,
    "serp_opportunity": 15,
    "competitor_gap": 15,
    "usefulness": 10,
    "ad_fit": 5,
    "feasibility": 5,
    "trust": 5,
}
CONFIDENCE = {"low", "medium", "high"}


def _valid_http_url(value: str) -> bool:
    try:
        parsed = urlparse(value)
        if parsed.scheme not in {"http", "https"} or not parsed.hostname:
            return False
        _ = parsed.port
        return True
    except (TypeError, ValueError):
        return False


def normalize_evidence_url(value: str) -> str:
    """Normalize URL variants for overlap auditing, not page equivalence."""
    parsed = urlparse(value.strip())
    host = (parsed.hostname or "").lower()
    if not host:
        return value.strip()
    if parsed.port:
        host = f"{host}:{parsed.port}"
    ignored = {"fbclid", "gclid", "mc_cid", "mc_eid"}
    query = urlencode(sorted(
        (key, val) for key, val in parse_qsl(parsed.query, keep_blank_values=True)
        if not key.lower().startswith("utm_") and key.lower() not in ignored
    ))
    path = parsed.path or "/"
    if path != "/":
        path = path.rstrip("/")
    return urlunparse((parsed.scheme.lower(), host, path, "", query, ""))


def validate_ballots(ballots: list[dict]) -> list[str]:
    errors: list[str] = []
    seen_agents: set[str] = set()
    for index, ballot in enumerate(ballots):
        prefix = f"ballot[{index}]"
        if not isinstance(ballot, dict):
            errors.append(f"{prefix}: ballot must be an object")
            continue
        agent = ballot.get("agent_id")
        if not isinstance(agent, str) or not agent.strip():
            errors.append(f"{prefix}: agent_id is required")
        elif agent in seen_agents:
            errors.append(f"{prefix}: duplicate agent_id {agent}")
        else:
            seen_agents.add(agent)

        nominations = ballot.get("nominations")
        if not isinstance(nominations, list) or not 1 <= len(nominations) <= 10:
            errors.append(f"{prefix}: nominations must contain 1 to 10 ranked projects")
            continue
        project_ids = []
        for n_index, nomination in enumerate(nominations):
            pfx = f"{prefix}.nominations[{n_index}]"
            if not isinstance(nomination, dict):
                errors.append(f"{pfx}: nomination must be an object")
                continue
            project_id = nomination.get("project_id")
            if not isinstance(project_id, str) or not project_id.strip():
                errors.append(f"{pfx}: project_id is required")
            else:
                project_ids.append(project_id)
            scores = nomination.get("scores")
            if not isinstance(scores, dict):
                errors.append(f"{pfx}: scores object is required")
            else:
                extra_dimensions = set(scores) - set(WEIGHTS)
                if extra_dimensions:
                    errors.append(f"{pfx}: unexpected score dimensions: {sorted(extra_dimensions)}")
                for dimension, weight in WEIGHTS.items():
                    value = scores.get(dimension)
                    if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 <= value <= 10:
                        errors.append(f"{pfx}: {dimension} must be a number from 0 to 10")
            for probability in ("top10_probability_pct", "top3_probability_pct"):
                value = nomination.get(probability)
                if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 <= value <= 100:
                    errors.append(f"{pfx}: {probability} must be a percentage from 0 to 100")
            if isinstance(nomination.get("top10_probability_pct"), (int, float)) and isinstance(nomination.get("top3_probability_pct"), (int, float)) and nomination["top3_probability_pct"] > nomination["top10_probability_pct"]:
                errors.append(f"{pfx}: top3 probability cannot exceed top10 probability")
            queries = nomination.get("query_cluster")
            if not isinstance(queries, list) or not 3 <= len(queries) <= 15 or any(not isinstance(q, str) or not q.strip() for q in queries):
                errors.append(f"{pfx}: query_cluster must contain 3 to 15 non-empty exact queries")
            rationale = nomination.get("forecast_rationale")
            if not isinstance(rationale, str) or len(rationale.strip()) < 50:
                errors.append(f"{pfx}: forecast_rationale must contain at least 50 characters")
            for base, low_key, high_key in (
                ("top10_probability_pct", "top10_probability_low_pct", "top10_probability_high_pct"),
                ("top3_probability_pct", "top3_probability_low_pct", "top3_probability_high_pct"),
            ):
                low, high = nomination.get(low_key), nomination.get(high_key)
                if any(isinstance(v, bool) or not isinstance(v, (int, float)) or not 0 <= v <= 100 for v in (low, high)):
                    errors.append(f"{pfx}: {low_key} and {high_key} must be percentages from 0 to 100")
                elif isinstance(nomination.get(base), (int, float)) and not low <= nomination[base] <= high:
                    errors.append(f"{pfx}: {base} must lie within its low/high range")
            confidence = nomination.get("confidence")
            if confidence not in CONFIDENCE:
                errors.append(f"{pfx}: confidence must be low, medium, or high")
            evidence = nomination.get("evidence")
            if not isinstance(evidence, list) or not evidence:
                errors.append(f"{pfx}: at least one evidence URL is required")
            else:
                for e_index, record in enumerate(evidence):
                    epfx = f"{pfx}.evidence[{e_index}]"
                    if not isinstance(record, dict):
                        errors.append(f"{epfx}: evidence record must be an object")
                        continue
                    url = record.get("url")
                    if not isinstance(url, str) or not _valid_http_url(url):
                        errors.append(f"{epfx}: url must be a valid http(s) URL")
                    accessed_on = record.get("accessed_on")
                    try:
                        date.fromisoformat(accessed_on) if isinstance(accessed_on, str) else None
                        if not isinstance(accessed_on, str):
                            raise ValueError()
                    except ValueError:
                        errors.append(f"{epfx}: accessed_on must be an ISO date (YYYY-MM-DD)")
                    claim = record.get("claim")
                    if not isinstance(claim, str) or len(claim.strip()) < 20:
                        errors.append(f"{epfx}: claim must describe the supported claim in at least 20 characters")
                    if record.get("source_type") not in {"primary", "secondary"}:
                        errors.append(f"{epfx}: source_type must be primary or secondary")
                    if record.get("evidence_kind") not in {"observed", "estimate", "hypothesis"}:
                        errors.append(f"{epfx}: evidence_kind must be observed, estimate, or hypothesis")
                    if record.get("evidence_role") not in {"google_serp", "search_demand", "competitor_test", "market_data", "user_problem", "other"}:
                        errors.append(f"{epfx}: evidence_role must classify the evidence purpose")
                    if record.get("collection_method") not in {"manual_google_check", "seo_tool", "official_source", "direct_product_test", "community_source", "other"}:
                        errors.append(f"{epfx}: collection_method must identify how evidence was collected")
                    if record.get("evidence_role") == "google_serp":
                        if record.get("evidence_kind") != "observed" or record.get("collection_method") != "manual_google_check":
                            errors.append(f"{epfx}: Google SERP evidence must be an observed manual Google check")
                        if isinstance(record.get("serp_position"), bool) or not isinstance(record.get("serp_position"), int) or not 1 <= record["serp_position"] <= 10:
                            errors.append(f"{epfx}: Google SERP evidence requires organic position 1 to 10")
                        if record.get("serp_country") != "US" or record.get("serp_language") != "en-US":
                            errors.append(f"{epfx}: Google SERP evidence must use US and en-US settings")
                        if not isinstance(record.get("serp_query"), str) or not record["serp_query"].strip():
                            errors.append(f"{epfx}: Google SERP evidence requires the exact query")
                        try:
                            date.fromisoformat(record.get("serp_observed_on", ""))
                        except (TypeError, ValueError):
                            errors.append(f"{epfx}: Google SERP evidence requires serp_observed_on as an ISO date")
                        capture = record.get("serp_capture")
                        if not isinstance(capture, dict):
                            errors.append(f"{epfx}: Google SERP evidence requires a private capture manifest")
                        else:
                            digest = capture.get("sha256")
                            if not isinstance(digest, str) or len(digest) != 64 or any(ch not in "0123456789abcdef" for ch in digest):
                                errors.append(f"{epfx}: SERP capture requires a lowercase SHA-256 digest")
                            relative = capture.get("relative_path")
                            if not isinstance(relative, str) or not relative.strip() or relative.startswith("/") or ".." in relative.split("/"):
                                errors.append(f"{epfx}: SERP capture path must be a safe relative path")
                            if capture.get("capture_method") != "manual_browser_screenshot" or capture.get("media_type") not in {"image/png", "image/jpeg", "application/pdf"}:
                                errors.append(f"{epfx}: SERP capture method or media type is unsupported")
                            try:
                                from datetime import datetime
                                captured_at = datetime.fromisoformat(capture.get("captured_at_utc", "").replace("Z", "+00:00"))
                                if captured_at.tzinfo is None:
                                    raise ValueError()
                            except (TypeError, ValueError):
                                errors.append(f"{epfx}: SERP capture requires captured_at_utc in ISO-8601 format with timezone")
                    elif any(key in record for key in ("serp_position", "serp_country", "serp_language", "serp_query", "serp_observed_on", "serp_capture")):
                        errors.append(f"{epfx}: SERP observation fields are only valid for google_serp evidence")
        if len(project_ids) != len(set(project_ids)):
            errors.append(f"{prefix}: a project may appear only once per ballot")
    return errors



def validate_evidence_approval(ballots: list[dict], approval: dict) -> list[str]:
    """Require every ballot citation to have a matching approved human-reviewed claim."""
    errors = []
    if not isinstance(approval, dict) or approval.get("review_status") != "human_review_approved":
        return ["evidence review must be produced by finalize_evidence_review.py"]
    approved = set()
    for source in approval.get("sources", []):
        if not isinstance(source, dict) or source.get("review_status") != "approved" or source.get("review_decision") != "approved":
            continue
        checks = source.get("review_checks", {})
        if not isinstance(checks, dict):
            continue
        if not isinstance(source.get("reviewer"), str) or not source["reviewer"].strip():
            continue
        if not isinstance(source.get("review_rationale"), str) or len(source["review_rationale"].strip()) < 20:
            continue
        try:
            reviewed_on = date.fromisoformat(source.get("reviewed_on", ""))
            if reviewed_on > date.today():
                continue
        except (TypeError, ValueError):
            continue
        source_url = source.get("url")
        if not isinstance(source_url, str) or not _valid_http_url(source_url):
            continue
        required = ("page_reachable_and_correct_destination", "page_content_supports_each_linked_claim", "publication_or_data_date_checked",
                    "us_market_relevance_confirmed", "source_type_confirmed")
        if any(checks.get(key) != "pass" for key in required):
            continue
        citations = source.get("citations", [])
        has_serp_claim = any(isinstance(c, dict) and c.get("evidence_role") == "google_serp" for c in citations)
        expected_serp_review = "pass" if has_serp_claim else "not_applicable"
        if checks.get("google_serp_claim_verified_if_applicable") != expected_serp_review:
            continue
        for citation in citations:
            if isinstance(citation, dict) and citation.get("claim_review_status") == "approved" and citation.get("us_market_relevance_status") == "pass":
                approved.add((citation.get("agent_id"), citation.get("project_id"),
                              normalize_evidence_url(source_url), citation.get("claim"),
                              citation.get("evidence_role"), citation.get("collection_method"),
                              citation.get("serp_query"), citation.get("serp_position"),
                              citation.get("serp_country"), citation.get("serp_language"),
                              citation.get("serp_observed_on"), *[(citation.get("serp_capture") or {}).get(field) for field in ("sha256", "relative_path", "captured_at_utc", "capture_method", "media_type")]))
    for ballot in ballots:
        for nomination in ballot.get("nominations", []):
            for record in nomination.get("evidence", []):
                key = (ballot.get("agent_id"), nomination.get("project_id"),
                       normalize_evidence_url(record.get("url", "")), record.get("claim"),
                       record.get("evidence_role"), record.get("collection_method"),
                       record.get("serp_query"), record.get("serp_position"),
                       record.get("serp_country"), record.get("serp_language"),
                       record.get("serp_observed_on"), *[(record.get("serp_capture") or {}).get(field) for field in ("sha256", "relative_path", "captured_at_utc", "capture_method", "media_type")])
                if key not in approved:
                    errors.append(f"unapproved or unmatched evidence claim: agent={key[0]} project={key[1]} url={key[2]}")
    return errors


def aggregate(ballots: list[dict], evidence_approval: dict | None = None) -> dict:
    errors = validate_ballots(ballots)
    if errors:
        raise ValueError("\n".join(errors))
    if evidence_approval is None:
        raise ValueError("approved evidence review is required before producing the final project ranking")
    approval_errors = validate_evidence_approval(ballots, evidence_approval)
    if approval_errors:
        raise ValueError("\n".join(approval_errors))

    projects: dict[str, dict] = defaultdict(lambda: {
        "project_id": "",
        "nominators": set(),
        "top_three": set(),
        "top_ten": set(),
        "scores": [],
        "top10_probabilities": [],
        "top3_probabilities": [],
        "top10_low": [],
        "top10_high": [],
        "top3_low": [],
        "top3_high": [],
        "rank_positions": [],
        "confidence": defaultdict(int),
        "evidence_urls": set(),
        "evidence_url_uses": defaultdict(int),
        "evidence_url_agents": defaultdict(set),
        "agent_evidence_urls": defaultdict(set),
        "total_evidence_citations": 0,
        "source_type_counts": defaultdict(int),
        "evidence_kind_counts": defaultdict(int),
        "evidence_role_counts": defaultdict(int),
        "collection_method_counts": defaultdict(int),
        "google_serp_queries": set(),
        "manual_google_serp_observations": 0,
        "seo_tool_estimate_citations": 0,
        "primary_evidence_domains": set(),
        "observed_evidence_domains": set(),
        "evidence_domains": set(),
        "domain_agents": defaultdict(set),
    })
    total_agents = len(ballots)
    for ballot in ballots:
        agent_id = ballot["agent_id"]
        for rank, nomination in enumerate(ballot["nominations"], start=1):
            item = projects[nomination["project_id"]]
            item["project_id"] = nomination["project_id"]
            item["top_ten"].add(agent_id)
            if rank <= 3:
                item["top_three"].add(agent_id)
            if rank == 1:
                item["nominators"].add(agent_id)
            scores = nomination["scores"]
            weighted = sum(scores[key] * weight for key, weight in WEIGHTS.items()) / sum(WEIGHTS.values()) * 10
            item["scores"].append(weighted)
            item["top10_probabilities"].append(nomination["top10_probability_pct"])
            item["top3_probabilities"].append(nomination["top3_probability_pct"])
            item["top10_low"].append(nomination["top10_probability_low_pct"])
            item["top10_high"].append(nomination["top10_probability_high_pct"])
            item["top3_low"].append(nomination["top3_probability_low_pct"])
            item["top3_high"].append(nomination["top3_probability_high_pct"])
            item["rank_positions"].append(rank)
            item["confidence"][nomination["confidence"]] += 1
            for evidence_record in nomination["evidence"]:
                evidence_url = evidence_record["url"]
                normalized_url = normalize_evidence_url(evidence_url)
                item["evidence_urls"].add(normalized_url)
                item["evidence_url_uses"][normalized_url] += 1
                item["evidence_url_agents"][normalized_url].add(agent_id)
                item["agent_evidence_urls"][agent_id].add(normalized_url)
                item["total_evidence_citations"] += 1
                item["source_type_counts"][evidence_record["source_type"]] += 1
                item["evidence_kind_counts"][evidence_record["evidence_kind"]] += 1
                item["evidence_role_counts"][evidence_record["evidence_role"]] += 1
                item["collection_method_counts"][evidence_record["collection_method"]] += 1
                if evidence_record["evidence_role"] == "google_serp":
                    item["manual_google_serp_observations"] += 1
                    item["google_serp_queries"].add(evidence_record["serp_query"])
                if evidence_record["collection_method"] == "seo_tool" and evidence_record["evidence_kind"] == "estimate":
                    item["seo_tool_estimate_citations"] += 1
                domain = (urlparse(normalized_url).hostname or "").lower()
                if evidence_record["source_type"] == "primary":
                    item["primary_evidence_domains"].add(domain)
                if evidence_record["evidence_kind"] == "observed":
                    item["observed_evidence_domains"].add(domain)
                item["evidence_domains"].add(domain)
                item["domain_agents"][domain].add(agent_id)

    results = []
    for project_id, item in projects.items():
        results.append({
            "project_id": project_id,
            "first_choice_votes": len(item["nominators"]),
            "first_choice_share_pct": round(100 * len(item["nominators"]) / total_agents, 2) if total_agents else 0,
            "top_three_votes": len(item["top_three"]),
            "top_three_share_pct": round(100 * len(item["top_three"]) / total_agents, 2) if total_agents else 0,
            "top_ten_votes": len(item["top_ten"]),
            "top_ten_share_pct": round(100 * len(item["top_ten"]) / total_agents, 2) if total_agents else 0,
            "median_weighted_score": round(statistics.median(item["scores"]), 2),
            "median_top10_probability_pct": round(statistics.median(item["top10_probabilities"]), 2),
            "median_top3_probability_pct": round(statistics.median(item["top3_probabilities"]), 2),
            "median_top10_low_pct": round(statistics.median(item["top10_low"]), 2),
            "median_top10_high_pct": round(statistics.median(item["top10_high"]), 2),
            "median_top3_low_pct": round(statistics.median(item["top3_low"]), 2),
            "median_top3_high_pct": round(statistics.median(item["top3_high"]), 2),
            "median_agent_rank": round(statistics.median(item["rank_positions"]), 2),
            "ballots_scored": len(item["scores"]),
            "confidence": dict(item["confidence"]),
            "unique_evidence_urls": len(item["evidence_urls"]),
            "total_evidence_citations": item["total_evidence_citations"],
            "source_type_counts": dict(item["source_type_counts"]),
            "primary_source_citation_share_pct": round(100 * item["source_type_counts"]["primary"] / item["total_evidence_citations"], 2) if item["total_evidence_citations"] else 0,
            "evidence_kind_counts": dict(item["evidence_kind_counts"]),
            "evidence_role_counts": dict(item["evidence_role_counts"]),
            "collection_method_counts": dict(item["collection_method_counts"]),
            "manual_google_serp_observations": item["manual_google_serp_observations"],
            "unique_google_serp_queries": len(item["google_serp_queries"]),
            "seo_tool_estimate_citations": item["seo_tool_estimate_citations"],
            "observed_claim_share_pct": round(100 * item["evidence_kind_counts"]["observed"] / item["total_evidence_citations"], 2) if item["total_evidence_citations"] else 0,
            "estimate_claim_share_pct": round(100 * item["evidence_kind_counts"]["estimate"] / item["total_evidence_citations"], 2) if item["total_evidence_citations"] else 0,
            "hypothesis_claim_share_pct": round(100 * item["evidence_kind_counts"]["hypothesis"] / item["total_evidence_citations"], 2) if item["total_evidence_citations"] else 0,
            "unique_primary_evidence_domains": len(item["primary_evidence_domains"]),
            "unique_observed_evidence_domains": len(item["observed_evidence_domains"]),
            "evidence_url_duplicate_citation_rate_pct": round(100 * (1 - len(item["evidence_urls"]) / item["total_evidence_citations"]), 2) if item["total_evidence_citations"] else 0,
            "agents_with_at_least_one_exclusive_url": sum(1 for urls in item["agent_evidence_urls"].values() if any(len(item["evidence_url_agents"][url]) == 1 for url in urls)),
            "agents_with_exclusive_url_share_pct": round(100 * sum(1 for urls in item["agent_evidence_urls"].values() if any(len(item["evidence_url_agents"][url]) == 1 for url in urls)) / len(item["agent_evidence_urls"]), 2) if item["agent_evidence_urls"] else 0,
            "unique_evidence_domains": len(item["evidence_domains"]),
            "shared_evidence_domains": sum(1 for agents in item["domain_agents"].values() if len(agents) > 1),
            "single_agent_evidence_domains": sum(1 for agents in item["domain_agents"].values() if len(agents) == 1),
            "max_agent_share_on_one_domain_pct": round(100 * max((len(agents) for agents in item["domain_agents"].values()), default=0) / len(item["scores"]), 2) if item["scores"] else 0,
            "reused_evidence_urls": sum(1 for uses in item["evidence_url_uses"].values() if uses > 1),
            "shared_evidence_url_count": sum(1 for agents in item["evidence_url_agents"].values() if len(agents) > 1),
            "max_agent_share_on_one_url_pct": round(100 * max((len(agents) for agents in item["evidence_url_agents"].values()), default=0) / len(item["scores"]), 2) if item["scores"] else 0,
            "shared_evidence_url_details": [
                {"url": url, "agent_count": len(agents), "agents": sorted(agents)}
                for url, agents in sorted(item["evidence_url_agents"].items()) if len(agents) > 1
            ],
            "evidence_url_use_counts": dict(sorted(item["evidence_url_uses"].items())),
            "evidence_urls": sorted(item["evidence_urls"]),
        })
    results.sort(key=lambda row: (
        row["median_top10_probability_pct"],
        row["first_choice_share_pct"],
        row["median_weighted_score"],
        row["top_three_share_pct"],
    ), reverse=True)
    return {
        "total_valid_agents": total_agents,
        "unique_projects": len(results),
        "weights": WEIGHTS,
        "evidence_review_status": evidence_approval["review_status"],
        "approved_evidence_sources": len(evidence_approval.get("sources", [])),
        "warning": "Agent-estimated Google ranking probabilities are forecasts, not measured frequencies or guarantees. Vote share is agent preference, not commercial success probability. Track realized rankings to calibrate forecasts. Shared models or sources can create correlated votes. Evidence URL normalization removes fragments and common tracking parameters for overlap auditing. Shared-domain counts and concentration are warning indicators only; they do not prove source independence, agent independence, or claim truth.",
        "ranked_projects": results,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="JSON file containing locked agent ballots")
    parser.add_argument("--evidence-review", type=Path, required=True, help="Human-reviewed and finalized evidence-approved.json")
    parser.add_argument("--output", type=Path, help="Write report JSON here; otherwise print it")
    args = parser.parse_args()
    try:
        ballots = json.loads(args.input.read_text(encoding="utf-8"))
        if not isinstance(ballots, list):
            raise ValueError("input must be a JSON array")
        evidence_approval = json.loads(args.evidence_review.read_text(encoding="utf-8"))
        report = aggregate(ballots, evidence_approval)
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
