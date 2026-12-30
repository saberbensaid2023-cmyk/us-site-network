"""Regression tests for the persistent task ledger."""
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    import sys
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module
load("create_team_task", ROOT / "scripts/create_team_task.py")
load("aggregate_votes", ROOT / "scripts/aggregate_votes.py")
LEDGER = load("team_runner", ROOT / "scripts/team_runner.py")
from test_team_tasks import TEAM, task
from test_vote_aggregation import ballot

class TeamLedgerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db = LEDGER.connect(Path(self.temp.name) / "ledger.sqlite3")
        LEDGER.create_task(self.db, task("task-one", target_agents=2), TEAM)

    def tearDown(self):
        self.db.close()
        self.temp.cleanup()

    def test_persists_jobs_and_reuses_team_for_new_task(self):
        LEDGER.create_task(self.db, task("task-two", target_agents=2), TEAM)
        rows = self.db.execute("SELECT agent_id FROM jobs WHERE task_id='task-two' ORDER BY agent_id").fetchall()
        self.assertEqual([r["agent_id"] for r in rows], ["us-researcher-000001", "us-researcher-000002"])

    def test_invalid_transition_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "invalid job transition"):
            LEDGER.transition_job(self.db, "task-one--us-researcher-000001", "validated")

    def test_valid_transition_and_audit_event(self):
        job = "task-one--us-researcher-000001"
        for state in ("queued", "leased", "running", "submitted"):
            LEDGER.transition_job(self.db, job, state)
        self.assertEqual(self.db.execute("SELECT status FROM jobs WHERE job_id=?", (job,)).fetchone()["status"], "submitted")
        self.assertEqual(self.db.execute("SELECT COUNT(*) AS n FROM events WHERE job_id=?", (job,)).fetchone()["n"], 5)

    def test_ballot_lock_requires_submitted_job_and_is_immutable(self):
        item = ballot("us-researcher-000001", "roofing-quote-checker")
        with self.assertRaisesRegex(ValueError, "only be locked"):
            LEDGER.lock_ballot(self.db, "task-one", item)
        LEDGER.transition_job(self.db, "task-one--us-researcher-000001", "queued")
        LEDGER.transition_job(self.db, "task-one--us-researcher-000001", "leased")
        LEDGER.transition_job(self.db, "task-one--us-researcher-000001", "running")
        LEDGER.transition_job(self.db, "task-one--us-researcher-000001", "submitted")
        digest = LEDGER.lock_ballot(self.db, "task-one", item)
        self.assertEqual(len(digest), 64)
        self.assertEqual(self.db.execute("SELECT status FROM jobs WHERE task_id='task-one' AND agent_id='us-researcher-000001'").fetchone()["status"], "validated")
        with self.assertRaisesRegex(ValueError, "already locked"):
            LEDGER.lock_ballot(self.db, "task-one", item)

    def test_finalize_requires_all_jobs_terminal(self):
        with self.assertRaisesRegex(ValueError, "unfinished"):
            LEDGER.finalize_task(self.db, "task-one")
        for agent in ("us-researcher-000001", "us-researcher-000002"):
            job = f"task-one--{agent}"
            for state in ("queued", "leased", "running", "failed"):
                LEDGER.transition_job(self.db, job, state)
        LEDGER.finalize_task(self.db, "task-one")
        self.assertEqual(self.db.execute("SELECT status FROM tasks WHERE task_id='task-one'").fetchone()["status"], "completed")

    def test_report_counts_only_real_locked_ballots(self):
        report = LEDGER.task_report(self.db, "task-one")
        self.assertEqual(report["locked_ballots"], 0)
        self.assertEqual(report["total_valid_agents"], 0)

if __name__ == "__main__":
    unittest.main()
