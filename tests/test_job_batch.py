"""Tests for deterministic campaign job-batch preparation."""
import importlib.util
import unittest
from pathlib import Path
SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "generate_job_batch.py"
SPEC = importlib.util.spec_from_file_location("generate_job_batch", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)

def manifest(**overrides):
    value = {"campaign_id":"us-pilot-2027-01","created_at":"2027-01-02T10:00:00Z","market":"US","task_version":"v1","ballot_schema_version":"v1","target_jobs":3,"max_concurrency":2,"max_cost_usd":0,"blind_voting":True,"status":"draft"}
    value.update(overrides)
    return value

class JobBatchTests(unittest.TestCase):
    def test_creates_deterministic_unique_queued_jobs(self):
        jobs = MODULE.build_jobs(manifest())
        self.assertEqual(len(jobs), 3)
        self.assertEqual(len({j["job_id"] for j in jobs}), 3)
        self.assertEqual(len({j["agent_id"] for j in jobs}), 3)
        self.assertEqual(jobs[0]["job_id"], "us-pilot-2027-01-000001")
        self.assertTrue(all(j["status"] == "queued" for j in jobs))
        self.assertTrue(all(j["provider"] is None and j["cost_usd"] is None for j in jobs))
    def test_rejects_non_us_market(self):
        with self.assertRaisesRegex(ValueError, "market must be US"):
            MODULE.build_jobs(manifest(market="CA"))
    def test_rejects_disabled_blind_voting(self):
        with self.assertRaisesRegex(ValueError, "blind_voting"):
            MODULE.build_jobs(manifest(blind_voting=False))
    def test_rejects_invalid_job_count(self):
        for count in (0, True, -1):
            with self.subTest(count=count), self.assertRaises(ValueError):
                MODULE.build_jobs(manifest(target_jobs=count))
    def test_rejects_negative_budget(self):
        with self.assertRaisesRegex(ValueError, "max_cost_usd"):
            MODULE.build_jobs(manifest(max_cost_usd=-1))

if __name__ == "__main__":
    unittest.main()
