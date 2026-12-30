#!/usr/bin/env python3
"""Persistent local task ledger for a reusable research roster.

This records task/job lifecycle and immutable ballots. It does not call an AI provider.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path

from create_team_task import _read, build_task_jobs
from aggregate_votes import validate_ballots, aggregate

SCHEMA = """
PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS teams (
 team_id TEXT PRIMARY KEY, config_json TEXT NOT NULL, created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS tasks (
 task_id TEXT PRIMARY KEY, team_id TEXT NOT NULL REFERENCES teams(team_id),
 manifest_json TEXT NOT NULL, status TEXT NOT NULL, created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS jobs (
 job_id TEXT PRIMARY KEY, task_id TEXT NOT NULL REFERENCES tasks(task_id),
 agent_id TEXT NOT NULL, status TEXT NOT NULL, job_json TEXT NOT NULL,
 UNIQUE(task_id, agent_id)
);
CREATE TABLE IF NOT EXISTS ballots (
 task_id TEXT NOT NULL REFERENCES tasks(task_id), agent_id TEXT NOT NULL,
 payload_json TEXT NOT NULL, sha256 TEXT NOT NULL, locked_at TEXT NOT NULL,
 PRIMARY KEY(task_id, agent_id)
);
CREATE TABLE IF NOT EXISTS agent_responses (
 task_id TEXT NOT NULL REFERENCES tasks(task_id), agent_id TEXT NOT NULL,
 response_json TEXT NOT NULL, sha256 TEXT NOT NULL, provider TEXT NOT NULL,
 model TEXT NOT NULL, execution_id TEXT, started_at TEXT NOT NULL,
 completed_at TEXT NOT NULL, usage_json TEXT NOT NULL,
 PRIMARY KEY(task_id, agent_id)
);
CREATE TABLE IF NOT EXISTS events (
 event_id INTEGER PRIMARY KEY AUTOINCREMENT, task_id TEXT NOT NULL,
 job_id TEXT, event_type TEXT NOT NULL, from_status TEXT, to_status TEXT,
 occurred_at TEXT NOT NULL, detail_json TEXT NOT NULL
);
"""
TRANSITIONS = {
 "planned": {"queued", "cancelled"},
 "queued": {"leased", "cancelled"},
 "leased": {"running", "queued", "failed"},
 "running": {"submitted", "timed_out", "failed"},
 "submitted": {"validated", "rejected"},
 "validated": set(), "rejected": set(), "timed_out": set(),
 "failed": set(), "cancelled": set()
}


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def connect(db_path: Path) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    return conn


def create_task(db: sqlite3.Connection, task: dict, team: dict) -> int:
    jobs = build_task_jobs(task, team)
    timestamp = now()
    try:
        with db:
            db.execute("INSERT INTO teams VALUES (?, ?, ?)", (
                team["team_id"], json.dumps(team, sort_keys=True), timestamp
            )) if not db.execute("SELECT 1 FROM teams WHERE team_id=?", (team["team_id"],)).fetchone() else None
            db.execute("INSERT INTO tasks VALUES (?, ?, ?, ?, ?)", (
                task["task_id"], team["team_id"], json.dumps(task, sort_keys=True),
                "planned", timestamp
            ))
            for job in jobs:
                db.execute("INSERT INTO jobs VALUES (?, ?, ?, ?, ?)", (
                    job["job_id"], task["task_id"], job["agent_id"], "planned",
                    json.dumps(job, sort_keys=True)
                ))
                db.execute("INSERT INTO events(task_id,job_id,event_type,from_status,to_status,occurred_at,detail_json) VALUES(?,?,?,?,?,?,?)", (
                    task["task_id"], job["job_id"], "job_created", None, "planned",
                    timestamp, "{}"
                ))
            db.execute("INSERT INTO events(task_id,event_type,from_status,to_status,occurred_at,detail_json) VALUES(?,?,?,?,?,?)", (
                task["task_id"], "task_created", None, "planned", timestamp,
                json.dumps({"target_agents": len(jobs)})
            ))
    except sqlite3.IntegrityError as exc:
        raise ValueError(f"task or agent job already exists; task IDs cannot be reused: {exc}") from exc
    return len(jobs)


def transition_job(db: sqlite3.Connection, job_id: str, new_status: str, detail: dict | None = None) -> None:
    with db:
        row = db.execute("SELECT task_id,status,job_json FROM jobs WHERE job_id=?", (job_id,)).fetchone()
        if row is None:
            raise ValueError(f"unknown job_id: {job_id}")
        old = row["status"]
        if new_status not in TRANSITIONS.get(old, set()):
            raise ValueError(f"invalid job transition: {old} -> {new_status}")
        db.execute("UPDATE jobs SET status=? WHERE job_id=?", (new_status, job_id))
        job = json.loads(row["job_json"])
        job["status"] = new_status
        db.execute("UPDATE jobs SET job_json=? WHERE job_id=?", (json.dumps(job, sort_keys=True), job_id))
        db.execute("INSERT INTO events(task_id,job_id,event_type,from_status,to_status,occurred_at,detail_json) VALUES(?,?,?,?,?,?,?)", (
            row["task_id"], job_id, "job_status_changed", old, new_status,
            now(), json.dumps(detail or {}, sort_keys=True)
        ))


def lock_ballot(db: sqlite3.Connection, task_id: str, ballot: dict) -> str:
    errors = validate_ballots([ballot])
    if errors:
        raise ValueError("invalid ballot: " + "; ".join(errors))
    agent_id = ballot["agent_id"]
    job = db.execute("SELECT status FROM jobs WHERE task_id=? AND agent_id=?", (task_id, agent_id)).fetchone()
    if job is None:
        raise ValueError("ballot agent_id has no job in this task")
    if job["status"] not in {"submitted", "validated"}:
        raise ValueError("ballot can only be locked after its job is submitted")
    payload = json.dumps(ballot, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    digest = hashlib.sha256(payload.encode("utf-8")).hexdigest()
    timestamp = now()
    try:
        with db:
            db.execute("INSERT INTO ballots VALUES (?, ?, ?, ?, ?)", (
                task_id, agent_id, payload, digest, timestamp
            ))
            db.execute("INSERT INTO events(task_id,event_type,from_status,to_status,occurred_at,detail_json) VALUES(?,?,?,?,?,?)", (
                task_id, "ballot_locked", None, "locked", timestamp,
                json.dumps({"agent_id": agent_id, "sha256": digest})
            ))
            if job["status"] == "submitted":
                db.execute("UPDATE jobs SET status='validated' WHERE task_id=? AND agent_id=?", (task_id, agent_id))
                db.execute("INSERT INTO events(task_id,event_type,from_status,to_status,occurred_at,detail_json) VALUES(?,?,?,?,?,?)", (
                    task_id, "job_status_changed", "submitted", "validated", timestamp,
                    json.dumps({"reason": "ballot passed validation and was locked", "agent_id": agent_id})
                ))
    except sqlite3.IntegrityError as exc:
        raise ValueError("ballot already locked; locked ballots are immutable") from exc
    return digest


def finalize_task(db: sqlite3.Connection, task_id: str) -> None:
    terminal = {"validated", "rejected", "timed_out", "failed", "cancelled"}
    rows = db.execute("SELECT status,COUNT(*) AS n FROM jobs WHERE task_id=? GROUP BY status", (task_id,)).fetchall()
    if not rows:
        raise ValueError("task has no jobs")
    unfinished = {row["status"]: row["n"] for row in rows if row["status"] not in terminal}
    if unfinished:
        raise ValueError(f"cannot finalize task while jobs are unfinished: {unfinished}")
    task = db.execute("SELECT status FROM tasks WHERE task_id=?", (task_id,)).fetchone()
    if task is None:
        raise ValueError(f"unknown task_id: {task_id}")
    if task["status"] == "completed":
        raise ValueError("task is already completed")
    timestamp = now()
    with db:
        db.execute("UPDATE tasks SET status='completed' WHERE task_id=?", (task_id,))
        db.execute("INSERT INTO events(task_id,event_type,from_status,to_status,occurred_at,detail_json) VALUES(?,?,?,?,?,?)", (
            task_id, "task_finalized", task["status"], "completed", timestamp, "{}"
        ))


def task_report(db: sqlite3.Connection, task_id: str) -> dict:
    task = db.execute("SELECT task_id,status,manifest_json FROM tasks WHERE task_id=?", (task_id,)).fetchone()
    if task is None:
        raise ValueError(f"unknown task_id: {task_id}")
    rows = db.execute("SELECT payload_json FROM ballots WHERE task_id=? ORDER BY agent_id", (task_id,)).fetchall()
    ballots = [json.loads(row["payload_json"]) for row in rows]
    report = aggregate(ballots) if ballots else {
        "total_valid_agents": 0, "unique_projects": 0, "ranked_projects": [],
        "warning": "No real ballots have been locked for this task."
    }
    jobs = db.execute("SELECT status,COUNT(*) AS n FROM jobs WHERE task_id=? GROUP BY status", (task_id,)).fetchall()
    report["task_id"] = task_id
    report["task_status"] = task["status"]
    report["job_status_counts"] = {row["status"]: row["n"] for row in jobs}
    report["locked_ballots"] = len(ballots)
    report["target_agents"] = json.loads(task["manifest_json"])["target_agents"]
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=Path(".state/research-team.sqlite3"))
    sub = parser.add_subparsers(dest="command", required=True)
    create = sub.add_parser("create-task")
    create.add_argument("task", type=Path)
    create.add_argument("--team", type=Path, default=Path("config/research-team.json"))
    status = sub.add_parser("status")
    status.add_argument("task_id")
    transition = sub.add_parser("transition")
    transition.add_argument("job_id")
    transition.add_argument("new_status", choices=sorted({x for values in TRANSITIONS.values() for x in values}))
    lock = sub.add_parser("lock-ballot")
    lock.add_argument("task_id")
    lock.add_argument("ballot", type=Path)
    finalize = sub.add_parser("finalize")
    finalize.add_argument("task_id")
    report = sub.add_parser("report")
    report.add_argument("task_id")
    args = parser.parse_args()
    try:
        db = connect(args.db)
        if args.command == "create-task":
            count = create_task(db, _read(args.task), _read(args.team))
            print(json.dumps({"task_id": _read(args.task)["task_id"], "planned_jobs": count, "provider_execution": "not_configured"}, indent=2))
        elif args.command == "status":
            task = db.execute("SELECT task_id,status FROM tasks WHERE task_id=?", (args.task_id,)).fetchone()
            if task is None:
                raise ValueError(f"unknown task_id: {args.task_id}")
            counts = {r["status"]: r["n"] for r in db.execute("SELECT status,COUNT(*) AS n FROM jobs WHERE task_id=? GROUP BY status", (args.task_id,))}
            print(json.dumps({"task_id": task["task_id"], "status": task["status"], "jobs": counts}, indent=2))
        elif args.command == "transition":
            transition_job(db, args.job_id, args.new_status)
            print(json.dumps({"job_id": args.job_id, "status": args.new_status}))
        elif args.command == "lock-ballot":
            ballot = _read(args.ballot)
            digest = lock_ballot(db, args.task_id, ballot)
            print(json.dumps({"task_id": args.task_id, "agent_id": ballot["agent_id"], "locked": True, "sha256": digest}))
        elif args.command == "finalize":
            finalize_task(db, args.task_id)
            print(json.dumps({"task_id": args.task_id, "status": "completed"}))
        elif args.command == "report":
            print(json.dumps(task_report(db, args.task_id), ensure_ascii=False, indent=2))
    except (OSError, json.JSONDecodeError, ValueError, sqlite3.Error) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
