"""Mocked tests for the Groq browser-search adapter; no API calls are made."""
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
ROOT = Path(__file__).resolve().parents[1]
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module
load("create_team_task", ROOT / "scripts/create_team_task.py")
load("aggregate_votes", ROOT / "scripts/aggregate_votes.py")
LEDGER = load("team_runner", ROOT / "scripts/team_runner.py")
GROQ = load("groq_agent", ROOT / "scripts/groq_agent.py")
from test_team_tasks import TEAM, task
from test_vote_aggregation import ballot

class FakeResponse:
    def __init__(self, value):
        self.value = value
    def __enter__(self):
        return self
    def __exit__(self, *args):
        return False
    def read(self):
        return json.dumps(self.value).encode()

class GroqAdapterTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db = LEDGER.connect(Path(self.temp.name) / "ledger.sqlite3")
        LEDGER.create_task(self.db, task("task-groq", target_agents=1), TEAM)

    def tearDown(self):
        self.db.close()
        self.temp.cleanup()

    def fake_payload(self, agent="us-researcher-000001"):
        envelope = {"ballot": ballot(agent, "exact-project"), "research_notes": "Detailed mocked research notes. " * 12}
        return {"id":"chatcmpl-mock-1","model":GROQ.MODEL,"choices":[{"finish_reason":"stop","message":{"content":json.dumps(envelope)}}],"usage":{"prompt_tokens":1200,"completion_tokens":900,"total_tokens":2100}}

    def test_prior_task_context_uses_notes_without_revealing_ballots(self):
        old = task("task-old", target_agents=1)
        LEDGER.create_task(self.db, old, TEAM)
        self.db.execute("UPDATE tasks SET status='completed' WHERE task_id='task-old'")
        envelope = {"ballot":{"agent_id":"us-researcher-000001","nominations":[{"project_id":"hidden-vote"}]},"research_notes":"Prior verified research finding. " * 10}
        self.db.execute("INSERT INTO agent_responses VALUES(?,?,?,?,?,?,?,?,?,?)", (
            "task-old","us-researcher-000001",json.dumps(envelope),"a"*64,"groq",GROQ.MODEL,
            "execution-old","2026-12-30T12:00:00+00:00","2026-12-30T12:01:00+00:00","{}"
        ))
        other = {"ballot":{"agent_id":"us-researcher-000002","nominations":[{"project_id":"other-agent-secret"}]},"research_notes":"Other agent private notes. " * 10}
        self.db.execute("INSERT INTO agent_responses VALUES(?,?,?,?,?,?,?,?,?,?)", ("task-old","us-researcher-000002",json.dumps(other),"b"*64,"groq",GROQ.MODEL,"execution-other","2026-12-30T12:00:00+00:00","2026-12-30T12:01:00+00:00","{}"))
        summaries = GROQ.prior_task_summaries(self.db,"us-market-research-core","task-groq","us-researcher-000001")
        self.assertEqual(len(summaries),1)
        self.assertIn("Prior verified research finding",summaries[0]["research_notes"][0]["notes"])
        self.assertNotIn("hidden-vote",json.dumps(summaries))
        self.assertNotIn("other-agent-secret",json.dumps(summaries))
        self.assertNotIn("Other agent private notes",json.dumps(summaries))

    def test_free_pilot_uses_conservative_token_budget_and_spacing(self):
        self.assertEqual(GROQ.MAX_COMPLETION_TOKENS, 2500)
        self.assertEqual(GROQ.run_one.__defaults__[0], 60.0)

    def test_response_schema_contract_exists(self):
        schema = json.loads((ROOT / "schemas/agent-response.schema.json").read_text())
        self.assertEqual(schema["required"], ["ballot", "research_notes"])
        self.assertEqual(schema["properties"]["research_notes"]["minLength"], 200)

    def test_requires_explicit_free_tier_acknowledgement(self):
        with self.assertRaisesRegex(ValueError, "GROQ_FREE_TIER_ACK"):
            GROQ.run_one(self.db,"task-groq","us-researcher-000001",ROOT,"test-key","NO",0)

    def test_successful_mock_call_locks_ballot_and_records_lineage(self):
        with patch.object(GROQ, "urlopen", return_value=FakeResponse(self.fake_payload())) as mocked:
            result = GROQ.run_one(self.db,"task-groq","us-researcher-000001",ROOT,"test-key","YES",0)
        self.assertEqual(result["status"],"validated")
        self.assertEqual(result["provider"],"groq")
        self.assertEqual(self.db.execute("SELECT COUNT(*) AS n FROM ballots").fetchone()["n"],1)
        self.assertEqual(self.db.execute("SELECT COUNT(*) AS n FROM agent_responses").fetchone()["n"],1)
        stored = self.db.execute("SELECT provider,model,execution_id FROM agent_responses").fetchone()
        self.assertEqual(stored["provider"],"groq")
        self.assertEqual(stored["execution_id"],"chatcmpl-mock-1")
        request = mocked.call_args.args[0]
        body = json.loads(request.data)
        self.assertEqual(body["model"],GROQ.MODEL)
        self.assertEqual(body["tools"],[{"type":"browser_search"}])
        self.assertEqual(request.headers["Authorization"],"Bearer test-key")
        self.assertNotIn("test-key",request.data.decode())


    def test_agent_response_cannot_submit_google_serp_evidence(self):
        payload = self.fake_payload()
        envelope = json.loads(payload["choices"][0]["message"]["content"])
        record = envelope["ballot"]["nominations"][0]["evidence"][0]
        record.update({
            "evidence_role": "google_serp",
            "collection_method": "manual_google_check",
            "serp_query": "exact target query",
            "serp_position": 2,
            "serp_country": "US",
            "serp_language": "en-US",
            "serp_observed_on": "2026-12-30",
            "serp_capture": {
                "sha256": "a" * 64,
                "relative_path": "captures/test.png",
                "captured_at_utc": "2026-12-30T10:00:00Z",
                "capture_method": "manual_browser_screenshot",
                "media_type": "image/png",
            },
        })
        payload["choices"][0]["message"]["content"] = json.dumps(envelope)
        with patch.object(GROQ, "urlopen", return_value=FakeResponse(payload)):
            with self.assertRaisesRegex(ValueError, "only the separate human capture"):
                GROQ.run_one(self.db,"task-groq","us-researcher-000001",ROOT,"test-key","YES",0)
        self.assertEqual(self.db.execute("SELECT COUNT(*) AS n FROM ballots").fetchone()["n"], 0)
        self.assertEqual(self.db.execute("SELECT status FROM jobs").fetchone()["status"], "failed")

    def test_wrong_agent_id_is_rejected(self):
        with patch.object(GROQ, "urlopen", return_value=FakeResponse(self.fake_payload("other-agent"))):
            with self.assertRaisesRegex(ValueError, "does not match"):
                GROQ.run_one(self.db,"task-groq","us-researcher-000001",ROOT,"test-key","YES",0)
        self.assertEqual(self.db.execute("SELECT status FROM jobs").fetchone()["status"],"failed")

    def test_no_response_is_not_counted_as_a_ballot(self):
        bad = {"id":"x","model":GROQ.MODEL,"choices":[{"finish_reason":"length","message":{"content":"{}"}}],"usage":{}}
        with patch.object(GROQ, "urlopen", return_value=FakeResponse(bad)):
            with self.assertRaisesRegex(ValueError, "truncated"):
                GROQ.run_one(self.db,"task-groq","us-researcher-000001",ROOT,"test-key","YES",0)
        self.assertEqual(self.db.execute("SELECT COUNT(*) AS n FROM ballots").fetchone()["n"],0)

if __name__ == "__main__":
    unittest.main()
