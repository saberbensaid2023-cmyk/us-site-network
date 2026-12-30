#!/usr/bin/env python3
"""Aggregate independent project-discovery ballots without inventing agent runs.

Input JSON: {"ballots": [{"agent_id": "...", "nominations": [...]}]}
Each nomination requires project_id, project_title, scores, confidence, evidence.
"""
from __future__ import annotations

import argparse
import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

WEIGHTS = {
    "user_pain": 15, "search_demand": 15, "serp_opportunity": 20,
    "competitor_gap": 15, "usefulness": 10, "ad_fit": 10,
    "feasibility": 10, "trust_safety": 5,
}
CONFIDENCE = {"low", "medium", "high"}


def validate_ballot(ballot: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    if not isinstance(ballot.get("agent_id"), str) or not ballot["agent_id"].strip():
        errors.append("missing agent_id")
    nominations = ballot.get("nominations")
    if not isinstance(nominations, list) or not nominations:
        errors.append("nominations must be a non-empty list")
        return errors
    if len(nominations) > 3:
        errors.append("maximum three nominations per agent")
    for i, n in enumerate(nominations):
        prefix = f"nomination[{i}]"
        for key in ("project_id", "project_title", "confidence", "scores", "evidence"):
            if key not in n:
                errors.append(f"{prefix}: missing {key}")
        if n.get("confidence") not in CONFIDENCE:
            errors.append(f"{prefix}: confidence must be low, medium, or high")
        scores = n.get("scores", {})
        if not isinstance(scores, dict):
            errors.append(f"{prefix}: scores must be an object")
            continue
        for key in WEIGHTS:
            value = scores.get(key)
            if not isinstance(value, (int, float)) or isinstance(value, bool) or not 0 <= value <= 10:
                errors.append(f"{prefix}: {key} must be a number from 0 to 10")
        evidence = n.get("evidence")
        if not isinstance(evidence, list) or not evidence:
            errors.append(f"{prefix}: at least one evidence record required")
        else:
            for j, item in enumerate(evidence):
                if not isinstance(item, dict) or not item.get("url") or not item.get("claim"):
                    errors.append(f"{prefix}: evidence[{j}] requires url and claim")
    return errors


def weighted_score(scores: dict[str, float]) -> float:
    return round(sum((scores[k] / 10) * weight for k, weight in WEIGHTS.items()), 2)


def aggregate(data: dict[str, Any]) -> dict[str, Any]:
    ballots = data.get("ballots", [])
    seen_agents: set[str] = set()
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    errors: list[str] = []
    valid_ballots = 0

    for idx, ballot in enumerate(ballots):
        problems = validate_ballot(ballot)
        if problems:
            errors.extend(f"ballot[{idx}] {p}" for p in problems)
            continue
        agent = ballot["agent_id"]
        if agent in seen_agents:
            errors.append(f"duplicate agent_id: {agent}")
            continue
        seen_agents.add(agent)
        valid_ballots += 1
        for n in ballot["nominations"]:
            entry = dict(n)
            entry["agent_id"] = agent
            entry["weighted_score"] = weighted_score(n["scores"])
            grouped[n["project_id"]].append(entry)

    results = []
    for project_id, nominations in grouped.items():
        scores = [n["weighted_score"] for n in nominations]
        confidence_counts = {c: sum(n["confidence"] == c for n in nominations) for c in sorted(CONFIDENCE)}
        evidence_urls = {e["url"] for n in nominations for e in n["evidence"]}
        top = max(nominations, key=lambda n: n["weighted_score"])
        results.append({
            "project_id": project_id,
            "project_title": top["project_title"],
            "nomination_count": len(nominations),
            "nomination_share_percent": round(100 * len(nominations) / valid_ballots, 2) if valid_ballots else 0,
            "top_three_share_percent": round(100 * sum(any(x["project_id"] == project_id for x in b["nominations"]) for b in []), 2),
            "median_weighted_score": round(statistics.median(scores), 2),
            "mean_weighted_score": round(statistics.mean(scores), 2),
            "confidence_counts": confidence_counts,
            "distinct_evidence_urls": len(evidence_urls),
            "evidence_urls": sorted(evidence_urls),
            "unknowns": sorted({u for n in nominations for u in n.get("unknowns", [])}),
            "risks": sorted({r for n in nominations for r in n.get("risks", [])}),
        })
    results.sort(key=lambda r: (r["nomination_count"], r["median_weighted_score"], r["distinct_evidence_urls"]), reverse=True)
    return {
        "valid_ballot_count": valid_ballots,
        "submitted_ballot_count": len(ballots),
        "invalid_or_duplicate_errors": errors,
        "weight_percentages": WEIGHTS,
        "results": results,
        "interpretation": "Vote share is agent nomination frequency, not probability of commercial success. Shared models and sources can create correlated votes.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        data = json.loads(args.input.read_text(encoding="utf-8"))
        report = aggregate(data)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"Input error: {exc}", file=sys.stderr)
        return 2
    rendered = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    if args.output:
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")
    return 1 if report["invalid_or_duplicate_errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
