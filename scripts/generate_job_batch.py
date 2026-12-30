#!/usr/bin/env python3
"""Create a deterministic queue-job batch from a campaign manifest.

This only prepares job records. It does not call an AI provider, enqueue work,
or represent completed/independent agent executions.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import re
import sys

def build_jobs(manifest: dict) -> list[dict]:
    required = {"campaign_id", "created_at", "market", "task_version", "ballot_schema_version", "target_jobs", "max_concurrency", "max_cost_usd", "blind_voting", "status"}
    missing = sorted(required - manifest.keys())
    if missing:
        raise ValueError(f"manifest missing required fields: {', '.join(missing)}")
    if manifest["market"] != "US":
        raise ValueError("market must be US")
    if manifest["blind_voting"] is not True:
        raise ValueError("blind_voting must be true")
    if manifest["status"] not in {"draft", "approved", "running", "paused", "completed", "cancelled"}:
        raise ValueError("invalid campaign status")
    count, concurrency = manifest["target_jobs"], manifest["max_concurrency"]
    if isinstance(count, bool) or not isinstance(count, int) or count < 1:
        raise ValueError("target_jobs must be a positive integer")
    if isinstance(concurrency, bool) or not isinstance(concurrency, int) or concurrency < 1:
        raise ValueError("max_concurrency must be a positive integer")
    budget = manifest["max_cost_usd"]
    if not isinstance(budget, (int, float)) or isinstance(budget, bool) or budget < 0:
        raise ValueError("max_cost_usd must be non-negative")
    for field in ("campaign_id", "created_at", "task_version", "ballot_schema_version"):
        if not isinstance(manifest[field], str) or not manifest[field].strip():
            raise ValueError(f"{field} must be a non-empty string")
    campaign = re.sub(r"[^A-Za-z0-9_-]+", "-", manifest["campaign_id"]).strip("-")
    if not campaign:
        raise ValueError("campaign_id must contain letters or digits")
    return [{
        "job_id": f"{campaign}-{i:06d}", "campaign_id": manifest["campaign_id"],
        "agent_id": f"agent-{i:06d}", "task_version": manifest["task_version"],
        "status": "queued", "created_at": manifest["created_at"],
        "lease_expires_at": None, "attempt": 0, "max_attempts": 2,
        "timeout_seconds": 900, "provider": None, "model": None,
        "usage_units": None, "cost_usd": None, "ballot_sha256": None,
        "failure_code": None,
    } for i in range(1, count + 1)]

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path, help="campaign manifest JSON")
    parser.add_argument("--output", type=Path, help="write JSONL to this path (default: stdout)")
    args = parser.parse_args()
    try:
        manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
        payload = "".join(json.dumps(job, sort_keys=True) + "\n" for job in build_jobs(manifest))
        if args.output:
            args.output.write_text(payload, encoding="utf-8")
        else:
            sys.stdout.write(payload)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
