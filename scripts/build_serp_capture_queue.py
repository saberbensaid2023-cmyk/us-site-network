#!/usr/bin/env python3
"""Build a deduplicated human Google SERP pilot queue from locked agent ballots.

This creates a research worklist only. It does not collect Google results, score
projects, create evidence, or imply that an agent nomination is a verified rank.
"""
from __future__ import annotations

import argparse
import json
import re
import statistics
import sys
from collections import defaultdict
from pathlib import Path

from aggregate_votes import validate_ballots


def normalize_query(query: str) -> str:
    return re.sub(r"\s+", " ", query.strip()).casefold()


def build_serp_queue(ballots: list[dict], limit: int = 50, max_per_project: int = 5) -> dict:
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
        raise ValueError("limit must be a positive integer")
    if isinstance(max_per_project, bool) or not isinstance(max_per_project, int) or max_per_project < 1:
        raise ValueError("max_per_project must be a positive integer")
    errors = validate_ballots(ballots)
    if errors:
        raise ValueError("Invalid ballots:\n" + "\n".join(errors))

    grouped: dict[str, dict] = {}
    for ballot in ballots:
        agent_id = ballot["agent_id"]
        for nomination_rank, nomination in enumerate(ballot["nominations"], start=1):
            project_id = nomination["project_id"]
            rankability = nomination["scores"]["rankability"]
            for raw_query in nomination["query_cluster"]:
                query = re.sub(r"\s+", " ", raw_query.strip())
                key = normalize_query(query)
                if not key:
                    continue
                item = grouped.setdefault(key, {
                    "query": query,
                    "agents": set(),
                    "projects": set(),
                    "agent_project_pairs": set(),
                    "agent_rankability": defaultdict(list),
                    "agent_nomination_ranks": defaultdict(list),
                })
                item["agents"].add(agent_id)
                item["projects"].add(project_id)
                pair = (agent_id, project_id)
                if pair not in item["agent_project_pairs"]:
                    item["agent_project_pairs"].add(pair)
                    item["agent_rankability"][agent_id].append(rankability)
                    item["agent_nomination_ranks"][agent_id].append(nomination_rank)

    rows = []
    for item in grouped.values():
        per_agent_rankability = [statistics.median(values) for values in item["agent_rankability"].values()]
        per_agent_nomination_rank = [statistics.median(values) for values in item["agent_nomination_ranks"].values()]
        rows.append({
            "query": item["query"],
            "agent_count": len(item["agents"]),
            "project_count": len(item["projects"]),
            "agent_project_count": len(item["agent_project_pairs"]),
            "agents": sorted(item["agents"]),
            "project_ids": sorted(item["projects"]),
            "median_rankability_score": round(statistics.median(per_agent_rankability), 2),
            "median_nomination_rank": round(statistics.median(per_agent_nomination_rank), 2),
            "status": "pending_manual_google_check",
        })

    rows.sort(key=lambda row: (
        -row["agent_count"],
        -row["median_rankability_score"],
        row["median_nomination_rank"],
        row["query"].casefold(),
    ))
    selected = []
    project_query_counts: dict[str, int] = defaultdict(int)
    for row in rows:
        eligible_projects = [
            project_id for project_id in row["project_ids"]
            if project_query_counts[project_id] < max_per_project
        ]
        if not eligible_projects:
            continue
        selected.append(row)
        for project_id in eligible_projects:
            project_query_counts[project_id] += 1
        if len(selected) >= limit:
            break
    return {
        "queue_type": "manual_google_serp_pilot",
        "status": "planning_only",
        "ballot_count": len(ballots),
        "unique_query_count": len(rows),
        "selected_query_count": len(selected),
        "max_queries_per_project": max_per_project,
        "selected_query_counts_by_project": dict(sorted(project_query_counts.items())),
        "selection_note": (
            "Priority is a worklist heuristic based on independent ballot coverage and median "
            "rankability scores. It is not a project vote, search-volume metric, Google ranking, "
            "or evidence of ranking feasibility. Review queries across different projects and "
            "inspect actual US/en-US Google organic results manually."
        ),
        "queries": selected,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="JSON array of locked, validated agent ballots")
    parser.add_argument("--limit", type=int, default=50, help="Maximum unique queries to include (default: 50)")
    parser.add_argument("--max-per-project", type=int, default=5, help="Maximum selected queries per project (default: 5)")
    parser.add_argument("--output", type=Path, help="Write queue JSON here; otherwise print it")
    args = parser.parse_args()
    try:
        ballots = json.loads(args.input.read_text(encoding="utf-8"))
        if not isinstance(ballots, list):
            raise ValueError("input must be a JSON array")
        result = build_serp_queue(ballots, args.limit, args.max_per_project)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    rendered = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
