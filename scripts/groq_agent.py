#!/usr/bin/env python3
"""Run one real research seat through Groq's free-tier API, with explicit opt-in.

Requires GROQ_API_KEY and GROQ_FREE_TIER_ACK=YES. No key is stored in this repo.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import os
import re
import sqlite3
import sys
import time
from datetime import datetime, timezone, timedelta
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from aggregate_votes import validate_ballots
from team_runner import connect, lock_ballot, transition_job

API_URL = "https://api.groq.com/openai/v1/chat/completions"
MODEL = "openai/gpt-oss-120b"
DAILY_SAFE_CAP = 90
RPM_SAFE_CAP = 8
MAX_COMPLETION_TOKENS = 2000


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _json_from_text(content: str) -> dict:
    text = content.strip()
    if text.startswith("```"):
        text = re.sub(r"^\`\`\`(?:json)?\s*", "", text, flags=re.IGNORECASE)
        text = re.sub(r"\s*\`\`\`$", "", text)
    value = json.loads(text)
    if not isinstance(value, dict):
        raise ValueError("model response must be a JSON object")
    return value


def _check_quota(db: sqlite3.Connection) -> None:
    day_start = utc_now().replace(hour=0, minute=0, second=0, microsecond=0).isoformat()
    day_count = db.execute(
        "SELECT COUNT(*) AS n FROM events WHERE event_type='provider_request_started' AND occurred_at>=?",
        (day_start,)
    ).fetchone()["n"]
    minute_count = db.execute(
        "SELECT COUNT(*) AS n FROM events WHERE event_type='provider_request_started' AND occurred_at>=?",
        ((utc_now() - timedelta(seconds=60)).isoformat(),)
    ).fetchone()["n"]
    if day_count >= DAILY_SAFE_CAP:
        raise ValueError(f"local safety cap reached: {DAILY_SAFE_CAP} provider requests per UTC day")
    if minute_count >= RPM_SAFE_CAP:
        raise ValueError(f"local safety cap reached: {RPM_SAFE_CAP} provider requests per minute")


def prior_task_summaries(db: sqlite3.Connection, team_id: str, current_task_id: str, agent_id: str, limit: int = 3) -> list[dict]:
    rows = db.execute(
        "SELECT task_id,manifest_json FROM tasks WHERE team_id=? AND task_id<>? AND status='completed' ORDER BY created_at DESC LIMIT ?",
        (team_id, current_task_id, limit)
    ).fetchall()
    summaries = []
    for row in rows:
        manifest = json.loads(row["manifest_json"])
        responses = db.execute(
            "SELECT agent_id,response_json FROM agent_responses WHERE task_id=? AND agent_id=? LIMIT 1",
            (row["task_id"], agent_id)
        ).fetchall()
        notes = []
        for response in responses:
            try:
                envelope = json.loads(response["response_json"])
                note = envelope.get("research_notes")
                if isinstance(note, str) and note.strip():
                    notes.append({"agent_id": response["agent_id"], "notes": note[:1800]})
            except json.JSONDecodeError:
                continue
        if notes:
            summaries.append({"task_id": row["task_id"], "title": manifest.get("title", row["task_id"]), "research_notes": notes})
    return summaries


def build_prompt(task: dict, agent_id: str, template: str) -> str:
    prior = task.get("_prior_task_summaries", [])
    prior_text = ""
    if task.get("prior_task_context_policy") == "summaries_only" and prior:
        prior_text = (
            "\nPRIOR CONTEXT FROM THIS SAME PERSISTENT AGENT ID ONLY (research notes only; no ballots or vote totals):\n"
            + json.dumps(prior, ensure_ascii=False)
            + "\nTreat this only as leads to independently verify or challenge. Do not copy previous nominations, "
              "do not infer previous vote counts, and continue exploring beyond these prior topics.\n"
        )
    return (
        "You are executing one blind research seat. Do not claim a capability you did not use.\n"
        f"Assigned agent_id: {agent_id}\n"
        f"Task ID: {task['task_id']}\n"
        f"Task title: {task['title']}\n"
        f"Task question: {task['prompt']}\n"
        f"Research scope: {json.dumps(task.get('research_scope', []), ensure_ascii=False)}\n"
        + prior_text +
        "You must use browser search to inspect real current US web results. Browser search is powered by Exa and is NOT proof of Google's exact organic SERP. Never describe Exa results as Google's top ten. This adapter cannot create or archive a Google screenshot, so do not submit any evidence item with evidence_role=google_serp. Record exact target queries and candidate competitor URLs as unverified leads in research_notes for a separate human Google check after ballots are locked. Clearly distinguish "
        "observed URLs from estimates. If you cannot inspect a required SERP, disclose the gap and "
        "lower confidence; never invent URLs, search volumes, CPC, backlinks or metrics.\n\n"
        "RESEARCH PROTOCOL:\n" + template + "\n\n"
        "OUTPUT CONTRACT: Return exactly one JSON object, no markdown fences, with keys "
        "'ballot' and 'research_notes'. 'ballot' must conform exactly to the supplied ballot "
        "contract, use the assigned agent_id, and contain 1-10 ranked exact projects. "
        "'research_notes' must be a detailed evidence-based account of the research process, "
        "including the most important SERP observations, competitor checks, unknowns and "
        "counterarguments. Do not reveal or infer any other agent's ballot or votes. "
        "Do not pad the list to reach ten projects.\n"
        "BALLOT CONTRACT:\n" + json.dumps(task["_ballot_schema"], ensure_ascii=False)
    )


def call_groq(api_key: str, prompt: str, timeout: int = 300) -> dict:
    body = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": "You are a careful independent US market research agent. Evidence integrity is more important than producing a long list."},
            {"role": "user", "content": prompt}
        ],
        "tools": [{"type": "browser_search"}],
        "tool_choice": "required",
        "temperature": 1,
        "top_p": 1,
        "max_completion_tokens": MAX_COMPLETION_TOKENS,
        "reasoning_effort": "low",
        "stream": False
    }
    request = Request(API_URL, data=json.dumps(body).encode("utf-8"), headers={
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }, method="POST")
    with urlopen(request, timeout=timeout) as response:
        payload = json.loads(response.read().decode("utf-8"))
    choices = payload.get("choices") or []
    if not choices:
        raise ValueError("Groq returned no completion choices")
    choice = choices[0]
    message = choice.get("message") or {}
    content = message.get("content")
    if not isinstance(content, str) or not content.strip():
        raise ValueError("Groq returned no text ballot")
    if choice.get("finish_reason") == "length":
        raise ValueError("response was truncated at the token limit; job not counted")
    return {"payload": payload, "content": content}


def run_one(db: sqlite3.Connection, task_id: str, agent_id: str, root: Path,
            api_key: str, free_tier_ack: str, sleep_seconds: float = 60.0) -> dict:
    if free_tier_ack != "YES":
        raise ValueError("set GROQ_FREE_TIER_ACK=YES only after confirming the account is on Groq's Free plan")
    if not api_key:
        raise ValueError("GROQ_API_KEY is missing")
    task_row = db.execute("SELECT manifest_json,status FROM tasks WHERE task_id=?", (task_id,)).fetchone()
    if task_row is None:
        raise ValueError(f"unknown task_id: {task_id}")
    if task_row["status"] not in {"planned", "approved", "running"}:
        raise ValueError(f"task cannot accept new jobs in status {task_row['status']}")
    job_row = db.execute("SELECT job_id,status,job_json FROM jobs WHERE task_id=? AND agent_id=?", (task_id, agent_id)).fetchone()
    if job_row is None:
        raise ValueError(f"no job assigned to {agent_id} in {task_id}")
    if job_row["status"] != "planned":
        raise ValueError(f"job must be planned before first provider run; current status is {job_row['status']}")
    task = json.loads(task_row["manifest_json"])
    template_path = root / "research" / "agent-task-template.md"
    schema_path = root / "research" / "agent-ballot.schema.json"
    template = template_path.read_text(encoding="utf-8")
    task["_ballot_schema"] = json.loads(schema_path.read_text(encoding="utf-8"))
    task["_prior_task_summaries"] = prior_task_summaries(db, task["team_id"], task_id, agent_id) if task.get("prior_task_context_policy") == "summaries_only" else []
    prompt = build_prompt(task, agent_id, template)

    # Sequential dispatch: one request per minute leaves room under the model's 8K TPM base limit.
    # The exact free-plan quota is account-specific; local request/day caps remain conservative.
    last = db.execute("SELECT occurred_at FROM events WHERE event_type='provider_request_started' ORDER BY event_id DESC LIMIT 1").fetchone()
    if last:
        elapsed = (utc_now() - datetime.fromisoformat(last["occurred_at"])).total_seconds()
        if elapsed < sleep_seconds:
            time.sleep(sleep_seconds - elapsed)
    _check_quota(db)
    job_id = job_row["job_id"]
    started = utc_now().isoformat()
    transition_job(db, job_id, "queued")
    transition_job(db, job_id, "leased")
    transition_job(db, job_id, "running")
    with db:
        db.execute("UPDATE tasks SET status='running' WHERE task_id=?", (task_id,))
        db.execute("INSERT INTO events(task_id,job_id,event_type,from_status,to_status,occurred_at,detail_json) VALUES(?,?,?,?,?,?,?)", (
            task_id, job_id, "provider_request_started", None, "running", started,
            json.dumps({"provider": "groq", "model": MODEL})
        ))
    try:
        result = call_groq(api_key, prompt)
        envelope = _json_from_text(result["content"])
        ballot = envelope.get("ballot")
        notes = envelope.get("research_notes")
        if not isinstance(ballot, dict) or not isinstance(notes, str) or len(notes.strip()) < 200:
            raise ValueError("response must include a valid ballot and at least 200 characters of research_notes")
        if ballot.get("agent_id") != agent_id:
            raise ValueError("returned ballot agent_id does not match assigned seat")
        errors = validate_ballots([ballot])
        if errors:
            raise ValueError("ballot validation failed: " + "; ".join(errors))
        if any(
            record.get("evidence_role") == "google_serp"
            for nomination in ballot["nominations"]
            for record in nomination["evidence"]
        ):
            raise ValueError(
                "agent responses cannot submit Google SERP observations; "
                "only the separate human capture and review workflow may add them"
            )
        payload = result["payload"]
        usage = payload.get("usage") or {}
        completed = utc_now().isoformat()
        raw = json.dumps(envelope, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        raw_sha = hashlib.sha256(raw.encode("utf-8")).hexdigest()
        execution_id = payload.get("id")
        provider_meta = {
            "provider": "groq", "model": payload.get("model", MODEL),
            "execution_id": execution_id, "started_at": started,
            "completed_at": completed, "prompt_tokens": usage.get("prompt_tokens"),
            "completion_tokens": usage.get("completion_tokens"), "total_tokens": usage.get("total_tokens"),
            "response_sha256": raw_sha, "cost_usd": None
        }
        with db:
            db.execute("INSERT INTO agent_responses(task_id,agent_id,response_json,sha256,provider,model,execution_id,started_at,completed_at,usage_json) VALUES(?,?,?,?,?,?,?,?,?,?)", (
                task_id, agent_id, raw, raw_sha, "groq", payload.get("model", MODEL),
                execution_id, started, completed, json.dumps(usage, sort_keys=True)
            ))
            current = json.loads(job_row["job_json"])
            current.update(provider_meta)
            db.execute("UPDATE jobs SET job_json=? WHERE job_id=?", (json.dumps(current, sort_keys=True), job_id))
            db.execute("INSERT INTO events(task_id,job_id,event_type,from_status,to_status,occurred_at,detail_json) VALUES(?,?,?,?,?,?,?)", (
                task_id, job_id, "provider_response_received", "running", "submitted", completed,
                json.dumps(provider_meta, sort_keys=True)
            ))
        transition_job(db, job_id, "submitted")
        digest = lock_ballot(db, task_id, ballot)
        return {"task_id": task_id, "agent_id": agent_id, "provider": "groq",
                "model": payload.get("model", MODEL), "execution_id": execution_id,
                "total_tokens": usage.get("total_tokens"), "response_sha256": raw_sha,
                "ballot_sha256": digest, "status": "validated"}
    except Exception as exc:
        current = db.execute("SELECT status FROM jobs WHERE job_id=?", (job_id,)).fetchone()["status"]
        if current == "running":
            transition_job(db, job_id, "failed", {"error_type": type(exc).__name__})
        elif current == "submitted":
            transition_job(db, job_id, "rejected", {"error_type": type(exc).__name__})
        with db:
            db.execute("INSERT INTO events(task_id,job_id,event_type,from_status,to_status,occurred_at,detail_json) VALUES(?,?,?,?,?,?,?)", (
                task_id, job_id, "provider_execution_failed", current, "failed", utc_now().isoformat(),
                json.dumps({"error_type": type(exc).__name__, "message": str(exc)[:500]})
            ))
        raise


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=Path(".state/research-team.sqlite3"))
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--task-id", required=True)
    parser.add_argument("--agent-id", required=True)
    args = parser.parse_args()
    try:
        result = run_one(connect(args.db), args.task_id, args.agent_id, args.root,
                         os.getenv("GROQ_API_KEY", ""), os.getenv("GROQ_FREE_TIER_ACK", ""))
        print(json.dumps(result, indent=2))
    except (OSError, ValueError, HTTPError, URLError, sqlite3.Error) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
