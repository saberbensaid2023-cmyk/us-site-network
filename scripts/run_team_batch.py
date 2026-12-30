#!/usr/bin/env python3
"""Dispatch a task's planned research seats sequentially through the Groq adapter."""
from __future__ import annotations
import argparse, json, os, sqlite3, sys
from pathlib import Path
from urllib.error import HTTPError, URLError
from groq_agent import run_one
from team_runner import connect

def run_batch(db, task_id, root, api_key, free_tier_ack, max_jobs=None, stop_on_error=False):
    task = db.execute("SELECT status FROM tasks WHERE task_id=?", (task_id,)).fetchone()
    if task is None:
        raise ValueError(f"unknown task_id: {task_id}")
    if task["status"] not in {"planned", "approved", "running"}:
        raise ValueError(f"task cannot run in status {task['status']}")
    rows = db.execute("SELECT agent_id FROM jobs WHERE task_id=? AND status='planned' ORDER BY agent_id", (task_id,)).fetchall()
    if max_jobs is not None:
        if isinstance(max_jobs, bool) or max_jobs < 1:
            raise ValueError("max_jobs must be a positive integer")
        rows = rows[:max_jobs]
    outcomes = []
    for row in rows:
        agent_id = row["agent_id"]
        try:
            result = run_one(db, task_id, agent_id, root, api_key, free_tier_ack)
            outcomes.append({"agent_id": agent_id, "status": "validated",
                             "execution_id": result.get("execution_id"),
                             "ballot_sha256": result.get("ballot_sha256")})
        except (HTTPError, URLError, OSError, ValueError, sqlite3.Error) as exc:
            outcomes.append({"agent_id": agent_id, "status": "failed",
                             "error_type": type(exc).__name__, "message": str(exc)[:300]})
            if "local safety cap reached" in str(exc) or stop_on_error:
                break
    counts = {}
    for item in outcomes:
        counts[item["status"]] = counts.get(item["status"], 0) + 1
    remaining = db.execute("SELECT COUNT(*) AS n FROM jobs WHERE task_id=? AND status='planned'", (task_id,)).fetchone()["n"]
    return {"task_id": task_id, "attempted": len(outcomes),
            "validated": counts.get("validated", 0), "failed": counts.get("failed", 0),
            "planned_remaining": remaining, "outcomes": outcomes}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=Path(".state/research-team.sqlite3"))
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--task-id", required=True)
    parser.add_argument("--max-jobs", type=int)
    parser.add_argument("--stop-on-error", action="store_true")
    args = parser.parse_args()
    try:
        result = run_batch(connect(args.db), args.task_id, args.root,
                           os.getenv("GROQ_API_KEY", ""), os.getenv("GROQ_FREE_TIER_ACK", ""),
                           args.max_jobs, args.stop_on_error)
        print(json.dumps(result, indent=2))
        return 0 if result["failed"] == 0 else 1
    except (OSError, ValueError, sqlite3.Error) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
