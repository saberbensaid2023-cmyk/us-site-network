"""Tests for the provisional blind-vote frequency report."""
import importlib.util
import json
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
SPEC = importlib.util.spec_from_file_location(
    "provisional_vote_report", ROOT / "scripts" / "provisional_vote_report.py"
)
REPORT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(REPORT)


def make_ballot(agent, project, score=8):
    return {
        "agent_id": agent,
        "nominations": [{
            "project_id": project,
            "scores": {
                "user_pain": score, "demand": score, "rankability": score,
                "serp_opportunity": score, "competitor_gap": score,
                "usefulness": score, "ad_fit": score, "feasibility": score,
                "trust": score,
            },
            "confidence": "medium",
            "top10_probability_pct": 60,
            "top3_probability_pct": 20,
            "top10_probability_low_pct": 40,
            "top10_probability_high_pct": 75,
            "top3_probability_low_pct": 10,
            "top3_probability_high_pct": 30,
            "query_cluster": ["query alpha", "query beta", "query gamma"],
            "forecast_rationale": "The project has a focused intent cluster and a plausible product gap to test against incumbent results.",
            "evidence": [{
                "url": "https://example.com/source",
                "accessed_on": "2026-12-30",
                "claim": "This source supports a specific, dated research claim for this project.",
                "source_type": "secondary",
                "evidence_kind": "observed",
                "evidence_role": "other",
                "collection_method": "other",
            }],
        }],
    }


class ProvisionalVoteReportTests(unittest.TestCase):
    def test_vote_shares_use_only_valid_locked_ballots_as_denominator(self):
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "ledger.sqlite3"
            db = sqlite3.connect(db_path)
            db.execute("CREATE TABLE tasks(task_id TEXT, status TEXT, manifest_json TEXT)")
            db.execute("CREATE TABLE jobs(task_id TEXT, status TEXT)")
            db.execute("CREATE TABLE ballots(task_id TEXT, agent_id TEXT, payload_json TEXT)")
            db.execute("INSERT INTO tasks VALUES(?,?,?)", (
                "pilot", "running", json.dumps({"target_agents": 20})
            ))
            db.executemany("INSERT INTO jobs VALUES(?,?)", [
                ("pilot", "validated"), ("pilot", "validated"),
                ("pilot", "failed"), ("pilot", "planned"),
            ])
            first = make_ballot("agent-a", "roof-quote-checker")
            second = make_ballot("agent-b", "roof-quote-checker")
            second_nom = make_ballot("agent-b", "appliance-repair-vs-replace")["nominations"][0]
            second["nominations"] = [second_nom, second["nominations"][0]]
            db.executemany("INSERT INTO ballots VALUES(?,?,?)", [
                ("pilot", "agent-a", json.dumps(first)),
                ("pilot", "agent-b", json.dumps(second)),
            ])
            db.commit()
            db.close()

            report = REPORT.build_report(db_path, "pilot")
            self.assertEqual(report["valid_locked_ballots"], 2)
            self.assertEqual(report["vote_denominator"], 2)
            self.assertEqual(report["target_agents"], 20)
            self.assertEqual(report["job_status_counts"], {"failed": 1, "planned": 1, "validated": 2})
            self.assertFalse(report["all_jobs_terminal"])
            self.assertEqual(report["unfinished_job_status_counts"], {"planned": 1})
            projects = {p["project_id"]: p for p in report["top_projects_by_nomination_share"]}
            self.assertEqual(projects["roof-quote-checker"]["nomination_share_pct"], 100.0)
            self.assertEqual(projects["roof-quote-checker"]["first_choice_share_pct"], 50.0)
            self.assertEqual(projects["appliance-repair-vs-replace"]["nomination_share_pct"], 50.0)

    def test_empty_ballot_set_reports_zero_denominator_without_fake_votes(self):
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "ledger.sqlite3"
            db = sqlite3.connect(db_path)
            db.execute("CREATE TABLE tasks(task_id TEXT, status TEXT, manifest_json TEXT)")
            db.execute("CREATE TABLE jobs(task_id TEXT, status TEXT)")
            db.execute("CREATE TABLE ballots(task_id TEXT, agent_id TEXT, payload_json TEXT)")
            db.execute("INSERT INTO tasks VALUES(?,?,?)", (
                "pilot", "planned", json.dumps({"target_agents": 20})
            ))
            db.execute("INSERT INTO jobs VALUES(?,?)", ("pilot", "planned"))
            db.commit()
            db.close()

            report = REPORT.build_report(db_path, "pilot")
            self.assertEqual(report["valid_locked_ballots"], 0)
            self.assertFalse(report["all_jobs_terminal"])
            self.assertEqual(report["top_projects_by_nomination_share"], [])


if __name__ == "__main__":
    unittest.main()
