#!/usr/bin/env python3
"""Build a provisional blind-vote frequency report from locked pilot ballots.

This reports nomination frequencies only. It does not approve evidence or certify
Google rankings, and it groups exact project_id values (semantic deduplication
requires a later review).
"""
from __future__ import annotations

import argparse
import json
import sqlite3
import statistics
from collections import defaultdict
from pathlib import Path

from aggregate_votes import WEIGHTS, validate_ballots


def build_report(db_path: Path, task_id: str) -> dict:
    db = sqlite3.connect(db_path)
    db.row_factory = sqlite3.Row
    try:
        task = db.execute(
            "SELECT status, manifest_json FROM tasks WHERE task_id=?", (task_id,)
        ).fetchone()
        if task is None:
            raise ValueError(f"unknown task_id: {task_id}")
        manifest = json.loads(task["manifest_json"])
        ballots = [
            json.loads(row["payload_json"])
            for row in db.execute(
                "SELECT payload_json FROM ballots WHERE task_id=? ORDER BY agent_id",
                (task_id,),
            )
        ]
        errors = validate_ballots(ballots)
        if errors:
            raise ValueError("locked ballot validation failed: " + "; ".join(errors))

        job_counts = {
            row["status"]: row["n"]
            for row in db.execute(
                "SELECT status, COUNT(*) AS n FROM jobs WHERE task_id=? GROUP BY status",
                (task_id,),
            )
        }
        total = len(ballots)
        projects = defaultdict(lambda: {
            "agents": set(), "first": set(), "top3": set(), "top10": set(),
            "scores": [], "top10_p": [], "top3_p": [],
            "top10_low": [], "top10_high": [], "top3_low": [], "top3_high": [],
            "ranks": [], "confidence": defaultdict(int),
        })
        weight_total = sum(WEIGHTS.values())
        for ballot in ballots:
            agent_id = ballot["agent_id"]
            seen = set()
            for rank, nomination in enumerate(ballot["nominations"], 1):
                pid = nomination["project_id"]
                if pid in seen:
                    raise ValueError(f"agent {agent_id} nominated {pid} more than once")
                seen.add(pid)
                item = projects[pid]
                item["agents"].add(agent_id)
                if rank == 1:
                    item["first"].add(agent_id)
                if rank <= 3:
                    item["top3"].add(agent_id)
                if rank <= 10:
                    item["top10"].add(agent_id)
                scores = nomination["scores"]
                item["scores"].append(
                    sum(scores[key] * weight for key, weight in WEIGHTS.items())
                    / weight_total * 10
                )
                for key, field in (
                    ("top10_probability_pct", "top10_p"),
                    ("top3_probability_pct", "top3_p"),
                    ("top10_probability_low_pct", "top10_low"),
                    ("top10_probability_high_pct", "top10_high"),
                    ("top3_probability_low_pct", "top3_low"),
                    ("top3_probability_high_pct", "top3_high"),
                ):
                    item[field].append(nomination[key])
                item["ranks"].append(rank)
                item["confidence"][nomination["confidence"]] += 1

        ranked = []
        for pid, item in projects.items():
            ranked.append({
                "project_id": pid,
                "project_label": pid.replace("-", " ").replace("_", " ").title(),
                "agents_nominating": len(item["agents"]),
                "nomination_share_pct": round(100 * len(item["agents"]) / total, 2) if total else 0,
                "first_choice_votes": len(item["first"]),
                "first_choice_share_pct": round(100 * len(item["first"]) / total, 2) if total else 0,
                "top_three_votes": len(item["top3"]),
                "top_three_share_pct": round(100 * len(item["top3"]) / total, 2) if total else 0,
                "top_ten_votes": len(item["top10"]),
                "top_ten_share_pct": round(100 * len(item["top10"]) / total, 2) if total else 0,
                "median_weighted_score": round(statistics.median(item["scores"]), 2),
                "median_top10_probability_pct": round(statistics.median(item["top10_p"]), 2),
                "median_top3_probability_pct": round(statistics.median(item["top3_p"]), 2),
                "top10_forecast_range_pct": [
                    round(statistics.median(item["top10_low"]), 2),
                    round(statistics.median(item["top10_high"]), 2),
                ],
                "top3_forecast_range_pct": [
                    round(statistics.median(item["top3_low"]), 2),
                    round(statistics.median(item["top3_high"]), 2),
                ],
                "median_agent_rank": round(statistics.median(item["ranks"]), 2),
                "ballots_scored": len(item["scores"]),
                "confidence": dict(item["confidence"]),
            })
        ranked.sort(key=lambda x: (
            x["nomination_share_pct"], x["first_choice_share_pct"],
            x["top_three_share_pct"], x["median_weighted_score"],
        ), reverse=True)
        attempted = sum(n for status, n in job_counts.items() if status != "planned")
        terminal_statuses = {"validated", "rejected", "timed_out", "failed", "cancelled"}
        unfinished = {status: count for status, count in job_counts.items() if status not in terminal_statuses}
        return {
            "task_id": task_id,
            "task_status": task["status"],
            "target_agents": manifest["target_agents"],
            "attempted_jobs": attempted,
            "job_status_counts": job_counts,
            "all_jobs_terminal": not unfinished,
            "unfinished_job_status_counts": unfinished,
            "valid_locked_ballots": total,
            "vote_denominator": total,
            "unique_exact_project_ids": len(ranked),
            "top_projects_by_nomination_share": ranked[:10],
            "interpretation": (
                "Provisional blind-vote frequencies only. Percentages use valid locked ballots "
                "as denominator, not planned seats. Exact project_id matching is used; similar "
                "ideas with different IDs still need semantic deduplication. These vote shares "
                "are not probabilities of business success. Google ranking claims require the "
                "separate manual US SERP capture and evidence-review gate."
            ),
        }
    finally:
        db.close()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=Path(".state/research-team.sqlite3"))
    parser.add_argument("--task-id", required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        report = build_report(args.db, args.task_id)
        rendered = json.dumps(report, ensure_ascii=False, indent=2)
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(rendered + "\n", encoding="utf-8")
        print(rendered)
    except (OSError, sqlite3.Error, json.JSONDecodeError, ValueError) as exc:
        parser.exit(1, f"ERROR: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
