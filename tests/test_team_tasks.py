"""Tests for repeatable tasks on a stable research-team roster."""
import importlib.util
import json
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "create_team_task.py"
SPEC = importlib.util.spec_from_file_location("create_team_task", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)

TEAM = {
    "team_id":"us-market-research-core", "roster_mode":"persistent",
    "pilot_agent_count":20, "max_roster_size":20000,
    "agent_id_prefix":"us-researcher-", "provider_policy":"unconfigured",
    "provider_allowlist":[], "default_paid_budget_usd":0
}
def task(task_id="task-alpha", **overrides):
    value = {
        "task_id":task_id, "team_id":"us-market-research-core",
        "created_at":"2026-12-30T12:00:00Z", "title":"Find the strongest niche",
        "prompt":"Research and rank exact US website product opportunities with evidence.",
        "market":"US", "task_version":"v1", "ballot_schema_version":"v1",
        "target_agents":3, "status":"draft", "blind_voting":True,
        "paid_budget_usd":0, "prior_task_context_policy":"summaries_only"
    }
    value.update(overrides)
    return value

class PersistentTeamTaskTests(unittest.TestCase):
    def test_same_roster_ids_reused_across_different_tasks(self):
        a = MODULE.build_task_jobs(task("task-alpha"), TEAM)
        b = MODULE.build_task_jobs(task("task-beta"), TEAM)
        self.assertEqual([x["agent_id"] for x in a], [x["agent_id"] for x in b])
        self.assertNotEqual([x["job_id"] for x in a], [x["job_id"] for x in b])
        self.assertTrue(all(x["status"] == "planned" for x in a + b))

    def test_task_uses_separate_ballot_and_context_policy_versions(self):
        jobs = MODULE.build_task_jobs(task(), TEAM)
        self.assertTrue(all(x["ballot_schema_version"] == "v1" for x in jobs))
        self.assertTrue(all(x["prior_task_context_policy"] == "summaries_only" for x in jobs))

    def test_rejects_team_mismatch(self):
        with self.assertRaisesRegex(ValueError, "does not match"):
            MODULE.build_task_jobs(task(team_id="another-team"), TEAM)

    def test_rejects_roster_overflow(self):
        with self.assertRaisesRegex(ValueError, "exceeds persistent team cap"):
            MODULE.build_task_jobs(task(target_agents=20001), TEAM)

    def test_paid_budget_blocked_until_provider_configured(self):
        with self.assertRaisesRegex(ValueError, "paid execution is blocked"):
            MODULE.build_task_jobs(task(paid_budget_usd=1), TEAM)

    def test_blind_voting_is_mandatory(self):
        with self.assertRaisesRegex(ValueError, "blind_voting"):
            MODULE.build_task_jobs(task(blind_voting=False), TEAM)

    def test_example_task_builds_a_repeatable_twenty_seat_batch(self):
        example = json.loads((ROOT / "research/reusable-task.example.json").read_text())
        team = json.loads((ROOT / "config/research-team.json").read_text())
        jobs = MODULE.build_task_jobs(example, team)
        self.assertEqual(len(jobs), 20)
        self.assertEqual(jobs[0]["agent_id"], "us-researcher-000001")
        self.assertEqual(jobs[-1]["agent_id"], "us-researcher-000020")
        self.assertEqual(len({job["job_id"] for job in jobs}), 20)

    def test_generated_job_matches_job_contract_fields(self):
        job = MODULE.build_task_jobs(task(), TEAM)[0]
        required = {"job_id","campaign_id","task_id","team_id","agent_id","task_version","ballot_schema_version","prior_task_context_policy","status","created_at","attempt","max_attempts","timeout_seconds"}
        self.assertTrue(required.issubset(job))
        self.assertEqual(job["status"], "planned")

    def test_team_config_and_schemas_are_valid_json(self):
        team = json.loads((ROOT / "config/research-team.json").read_text())
        self.assertEqual(team["roster_mode"], "persistent")
        for path in [ROOT / "schemas/research-team.schema.json", ROOT / "schemas/research-task.schema.json"]:
            self.assertIsInstance(json.loads(path.read_text()), dict)

if __name__ == "__main__":
    unittest.main()
