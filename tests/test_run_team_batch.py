"""Mocked orchestration tests; no provider calls are made."""
import importlib.util, sys, tempfile, unittest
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
load("groq_agent", ROOT / "scripts/groq_agent.py")
BATCH = load("run_team_batch", ROOT / "scripts/run_team_batch.py")
from test_team_tasks import TEAM, task

class BatchRunnerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db = LEDGER.connect(Path(self.temp.name) / "ledger.sqlite3")
        LEDGER.create_task(self.db, task("batch-task", target_agents=4), TEAM)
    def tearDown(self):
        self.db.close()
        self.temp.cleanup()
    def test_dispatches_planned_seats_in_stable_order(self):
        def fake(db, task_id, agent_id, root, api_key, ack):
            return {"status":"validated", "execution_id":"exec-" + agent_id, "ballot_sha256":"a"*64}
        with patch.object(BATCH, "run_one", side_effect=fake) as mocked:
            result = BATCH.run_batch(self.db, "batch-task", ROOT, "key", "YES", max_jobs=3)
        self.assertEqual([call.args[2] for call in mocked.call_args_list],
                         ["us-researcher-000001","us-researcher-000002","us-researcher-000003"])
        self.assertEqual(result["attempted"], 3)
        self.assertEqual(result["validated"], 3)
        self.assertEqual(result["planned_remaining"], 4)
    def test_continues_after_one_failed_seat(self):
        def fake(db, task_id, agent_id, root, api_key, ack):
            if agent_id.endswith("000002"):
                raise ValueError("mock failure")
            return {"status":"validated", "execution_id":"ok", "ballot_sha256":"b"*64}
        with patch.object(BATCH, "run_one", side_effect=fake):
            result = BATCH.run_batch(self.db, "batch-task", ROOT, "key", "YES")
        self.assertEqual(result["attempted"], 4)
        self.assertEqual(result["validated"], 3)
        self.assertEqual(result["failed"], 1)
    def test_stops_on_local_quota_guard(self):
        def fake(db, task_id, agent_id, root, api_key, ack):
            raise ValueError("local safety cap reached: 90 provider requests per UTC day")
        with patch.object(BATCH, "run_one", side_effect=fake) as mocked:
            result = BATCH.run_batch(self.db, "batch-task", ROOT, "key", "YES")
        self.assertEqual(mocked.call_count, 1)
        self.assertEqual(result["attempted"], 1)
        self.assertEqual(result["planned_remaining"], 4)
    def test_rejects_unknown_task_and_invalid_limit(self):
        with self.assertRaisesRegex(ValueError, "unknown task_id"):
            BATCH.run_batch(self.db, "missing", ROOT, "key", "YES")
        with self.assertRaisesRegex(ValueError, "positive integer"):
            BATCH.run_batch(self.db, "batch-task", ROOT, "key", "YES", max_jobs=0)

if __name__ == "__main__":
    unittest.main()
