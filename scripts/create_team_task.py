#!/usr/bin/env python3
"""Prepare a new task for a reusable research team; does not execute agents."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import re
import sys


def _read(path: Path) -> dict:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return value


def build_task_jobs(task: dict, team: dict) -> list[dict]:
    task_required = {
        "task_id", "team_id", "created_at", "title", "prompt", "market",
        "task_version", "ballot_schema_version", "target_agents", "status",
        "blind_voting", "paid_budget_usd", "prior_task_context_policy",
    }
    missing = sorted(task_required - task.keys())
    if missing:
        raise ValueError("task missing required fields: " + ", ".join(missing))
    team_required = {
        "team_id", "roster_mode", "pilot_agent_count", "max_roster_size",
        "agent_id_prefix", "provider_policy", "provider_allowlist",
        "default_paid_budget_usd",
    }
    missing = sorted(team_required - team.keys())
    if missing:
        raise ValueError("team missing required fields: " + ", ".join(missing))
    if task["team_id"] != team["team_id"]:
        raise ValueError("task team_id does not match configured persistent team")
    if task["market"] != "US":
        raise ValueError("market must be US")
    if task["blind_voting"] is not True:
        raise ValueError("blind_voting must be true")
    if task["status"] not in {"draft", "approved", "queued", "running", "paused", "completed", "cancelled"}:
        raise ValueError("invalid task status")
    if task["prior_task_context_policy"] not in {"none", "summaries_only"}:
        raise ValueError("invalid prior_task_context_policy")
    count = task["target_agents"]
    cap = team["max_roster_size"]
    if isinstance(count, bool) or not isinstance(count, int) or count < 1:
        raise ValueError("target_agents must be a positive integer")
    if isinstance(cap, bool) or not isinstance(cap, int) or not 1 <= cap <= 20000:
        raise ValueError("max_roster_size must be between 1 and 20000")
    if count > cap:
        raise ValueError(f"target_agents exceeds persistent team cap ({cap})")
    if team["roster_mode"] != "persistent":
        raise ValueError("team roster_mode must be persistent")
    if not isinstance(task["paid_budget_usd"], (int, float)) or isinstance(task["paid_budget_usd"], bool) or task["paid_budget_usd"] < 0:
        raise ValueError("paid_budget_usd must be non-negative")
    if not isinstance(team["default_paid_budget_usd"], (int, float)) or isinstance(team["default_paid_budget_usd"], bool) or team["default_paid_budget_usd"] < 0:
        raise ValueError("team default_paid_budget_usd must be non-negative")
    if task["paid_budget_usd"] > 0 and team["provider_policy"] == "unconfigured":
        raise ValueError("paid execution is blocked while provider_policy is unconfigured")
    for field in ("task_id", "created_at", "title", "prompt", "task_version", "ballot_schema_version"):
        if not isinstance(task[field], str) or not task[field].strip():
            raise ValueError(f"{field} must be a non-empty string")
    prefix = team["agent_id_prefix"]
    if not isinstance(prefix, str) or not re.fullmatch(r"[a-z0-9-]+", prefix):
        raise ValueError("agent_id_prefix must contain lowercase letters, digits or hyphens")
    task_slug = re.sub(r"[^a-z0-9-]+", "-", task["task_id"].lower()).strip("-")
    if not task_slug:
        raise ValueError("task_id must contain letters or digits")
    jobs = []
    for index in range(1, count + 1):
        seat = f"{prefix}{index:06d}"
        jobs.append({
            "job_id": f"{task_slug}--{seat}",
            "campaign_id": task["task_id"],
            "task_id": task["task_id"],
            "team_id": team["team_id"],
            "agent_id": seat,
            "task_version": task["task_version"],
            "ballot_schema_version": task["ballot_schema_version"],
            "prior_task_context_policy": task["prior_task_context_policy"],
            "status": "planned",
            "created_at": task["created_at"],
            "lease_expires_at": None,
            "attempt": 0,
            "max_attempts": 2,
            "timeout_seconds": 900,
            "provider": None,
            "model": None,
            "usage_units": None,
            "cost_usd": None,
            "ballot_sha256": None,
            "failure_code": None,
        })
    return jobs


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", type=Path, help="task manifest JSON")
    parser.add_argument("--team", type=Path, default=Path("config/research-team.json"))
    parser.add_argument("--output", type=Path, help="write JSONL (default: stdout)")
    args = parser.parse_args()
    try:
        jobs = build_task_jobs(_read(args.task), _read(args.team))
        rendered = "".join(json.dumps(job, sort_keys=True) + "\\n" for job in jobs)
        if args.output:
            args.output.write_text(rendered, encoding="utf-8")
        else:
            sys.stdout.write(rendered)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
