#!/usr/bin/env python3
"""Validate and aggregate independent project ballots without inventing votes.

Input: UTF-8 JSON array of ballots. Output: ranked JSON report.
No AI provider is called here; this is the auditable aggregation layer.
"""
from __future__ import annotations

import argparse
import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path
from urllib.parse import urlparse

WEIGHTS = {
    "user_pain": 15,
    "demand": 15,
    "rankability": 25,
    "serp_opportunity": 15,
    "competitor_gap": 15,
    "usefulness": 10,
    "ad_fit": 10,
    "feasibility": 10,
    "trust": 5,
}
CONFIDENCE = {"low", "medium", "high"}


def _valid_http_url(value: str) -> bool:
    try:
        parsed = urlparse(value)
        return parsed.scheme in {"http", "https"} and bool(parsed.netloc)
    except (TypeError, ValueError):
        return False


def validate_ballots(ballots: list[dict]) -> list[str]:
    errors: list[str] = []
    seen_agents: set[str] = set()
    for index, ballot in enumerate(ballots):
        prefix = f"ballot[{index}]"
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
                for dimension, weight in WEIGHTS.items():
                    value = scores.get(dimension)
                    if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 <= value <= 10:
                        errors.append(f"{pfx}: {dimension} must be a number from 0 to 10")
            for probability in ("top10_probability_pct", "top3_probability_pct"):\n                value = nomination.get(probability)\n                if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 <= value <= 100:\n                    errors.append(f"{pfx}: {probability} must be a percentage from 0 to 100")\n            if isinstance(nomination.get("top10_probability_pct"), (int, float)) and isinstance(nomination.get("top3_probability_pct"), (int, float)) and nomination["top3_probability_pct"] > nomination["top10_probability_pct"]:\n                errors.append(f"{pfx}: top3 probability cannot exceed top10 probability")\n            confidence = nomination.get("confidence")
            if confidence not in CONFIDENCE:
                errors.append(f"{pfx}: confidence must be low, medium, or high")
            evidence = nomination.get("evidence")
            if not isinstance(evidence, list) or not evidence:
                errors.append(f"{pfx}: at least one evidence URL is required")
            elif any(not isinstance(url, str) or not _valid_http_url(url) for url in evidence):
                errors.append(f"{pfx}: evidence entries must be valid http(s) URLs")
        if len(project_ids) != len(set(project_ids)):
            errors.append(f"{prefix}: a project may appear only once per ballot")
    return errors


def aggregate(ballots: list[dict]) -> dict:
    errors = validate_ballots(ballots)
    if errors:
        raise ValueError("\n".join(errors))

    projects: dict[str, dict] = defaultdict(lambda: {
        "project_id": "",
        "nominators": set(),
        "top_three": set(),
        "scores": [],
        "top10_probabilities": [],
        "top3_probabilities": [],
        "rank_positions": [],
        "confidence": defaultdict(int),
        "evidence_urls": set(),
    })
    total_agents = len(ballots)
    for ballot in ballots:
        agent_id = ballot["agent_id"]
        for rank, nomination in enumerate(ballot["nominations"], start=1):
            item = projects[nomination["project_id"]]
            item["project_id"] = nomination["project_id"]
            item["top_three"].add(agent_id)
            if rank == 1:
                item["nominators"].add(agent_id)
            scores = nomination["scores"]
            weighted = sum(scores[key] * weight for key, weight in WEIGHTS.items()) / sum(WEIGHTS.values()) * 10
            item["scores"].append(weighted)
            item["top10_probabilities"].append(nomination["top10_probability_pct"])
            item["top3_probabilities"].append(nomination["top3_probability_pct"])
            item["rank_positions"].append(rank)
            item["confidence"][nomination["confidence"]] += 1
            item["evidence_urls"].update(nomination["evidence"])

    results = []
    for project_id, item in projects.items():
        results.append({
            "project_id": project_id,
            "first_choice_votes": len(item["nominators"]),
            "first_choice_share_pct": round(100 * len(item["nominators"]) / total_agents, 2) if total_agents else 0,
            "top_three_votes": len(item["top_three"]),
            "top_three_share_pct": round(100 * len(item["top_three"]) / total_agents, 2) if total_agents else 0,
            "median_weighted_score": round(statistics.median(item["scores"]), 2),
            "median_top10_probability_pct": round(statistics.median(item["top10_probabilities"]), 2),
            "median_top3_probability_pct": round(statistics.median(item["top3_probabilities"]), 2),
            "median_agent_rank": round(statistics.median(item["rank_positions"]), 2),\n            "median_top10_probability_pct": round(statistics.median(item["top10_probabilities"]), 2),\n            "median_top3_probability_pct": round(statistics.median(item["top3_probabilities"]), 2),\n            "median_agent_rank": round(statistics.median(item["rank_positions"]), 2),
            "ballots_scored": len(item["scores"]),
            "confidence": dict(item["confidence"]),
            "unique_evidence_urls": len(item["evidence_urls"]),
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
        "warning": "Agent-estimated Google ranking probabilities are forecasts, not measured frequencies or guarantees. Vote share is agent preference, not commercial success probability. Track realized rankings to calibrate forecasts. Shared models or sources can create correlated votes.",
        "ranked_projects": results,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="JSON file containing locked agent ballots")
    parser.add_argument("--output", type=Path, help="Write report JSON here; otherwise print it")
    args = parser.parse_args()
    try:
        ballots = json.loads(args.input.read_text(encoding="utf-8"))
        if not isinstance(ballots, list):
            raise ValueError("input must be a JSON array")
        report = aggregate(ballots)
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
