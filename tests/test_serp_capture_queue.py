"""Tests for the deduplicated manual Google SERP pilot queue."""
import importlib.util
import sys
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "build_serp_capture_queue.py"
sys.path.insert(0, str(SCRIPT.parent))
SPEC = importlib.util.spec_from_file_location("build_serp_capture_queue", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def make_ballot(agent, project, queries, rankability=8):
    return {
        "agent_id": agent,
        "nominations": [{
            "project_id": project,
            "scores": {
                "user_pain": 7, "demand": 7, "rankability": rankability,
                "serp_opportunity": 7, "competitor_gap": 7, "usefulness": 8,
                "ad_fit": 6, "feasibility": 7, "trust": 8,
            },
            "confidence": "medium",
            "top10_probability_pct": 55, "top3_probability_pct": 15,
            "top10_probability_low_pct": 30, "top10_probability_high_pct": 70,
            "top3_probability_low_pct": 5, "top3_probability_high_pct": 25,
            "query_cluster": queries,
            "forecast_rationale": "The project has a focused search intent and a testable content gap in current competitor pages.",
            "evidence": [{
                "url": "https://example.com/research",
                "accessed_on": "2026-12-30",
                "claim": "This page supports the stated competitor and user problem observation.",
                "source_type": "secondary",
                "evidence_kind": "observed",
                "evidence_role": "other",
                "collection_method": "other",
            }],
        }],
    }


class SerpCaptureQueueTests(unittest.TestCase):
    def test_deduplicates_case_and_whitespace_and_counts_independent_agents(self):
        ballots = [
            make_ballot("agent-a", "project-a", ["roof pitch calculator", "Roof replacement cost", "another unique query"]),
            make_ballot("agent-b", "project-b", ["  ROOF   PITCH CALCULATOR ", "roof replacement cost", "third unique query"], 6),
        ]
        result = MODULE.build_serp_queue(ballots)
        self.assertEqual(result["status"], "planning_only")
        self.assertEqual(result["unique_query_count"], 4)
        top = result["queries"][0]
        self.assertEqual(top["query"], "roof pitch calculator")
        self.assertEqual(top["agent_count"], 2)
        self.assertEqual(top["project_count"], 2)
        self.assertEqual(top["median_rankability_score"], 7)
        self.assertEqual(top["status"], "pending_manual_google_check")

    def test_limit_is_applied_after_deduplication_and_sorting(self):
        ballots = [make_ballot("agent-a", "project-a", ["alpha query", "beta query", "gamma query"])]
        result = MODULE.build_serp_queue(ballots, limit=2)
        self.assertEqual(result["unique_query_count"], 3)
        self.assertEqual(result["selected_query_count"], 2)



    def test_duplicate_query_entries_do_not_inflate_agent_weight(self):
        one_agent = make_ballot(
            "agent-a", "project-a",
            ["same target query", "SAME TARGET QUERY", " same   target query "],
            rankability=9,
        )
        other_agent = make_ballot("agent-b", "project-b", ["same target query", "another query b", "third query b"], rankability=5)
        result = MODULE.build_serp_queue([one_agent, other_agent])
        row = result["queries"][0]
        self.assertEqual(row["agent_count"], 2)
        self.assertEqual(row["project_count"], 2)
        self.assertEqual(row["agent_project_count"], 2)
        self.assertEqual(row["median_rankability_score"], 7)

    def test_selection_caps_queries_per_project_for_broader_coverage(self):
        queries_a = [f"project alpha query {i}" for i in range(1, 8)]
        queries_b = [f"project beta query {i}" for i in range(1, 8)]
        ballots = [
            make_ballot("agent-a", "project-a", queries_a),
            make_ballot("agent-b", "project-b", queries_b),
        ]
        result = MODULE.build_serp_queue(ballots, limit=50, max_per_project=3)
        counts = result["selected_query_counts_by_project"]
        self.assertEqual(counts["project-a"], 3)
        self.assertEqual(counts["project-b"], 3)
        self.assertEqual(result["selected_query_count"], 6)

    def test_rejects_invalid_ballots_and_nonpositive_limit(self):
        with self.assertRaisesRegex(ValueError, "Invalid ballots"):
            MODULE.build_serp_queue([{"agent_id": "bad"}])
        with self.assertRaisesRegex(ValueError, "positive integer"):
            MODULE.build_serp_queue([], limit=0)
        with self.assertRaisesRegex(ValueError, "positive integer"):
            MODULE.build_serp_queue([], max_per_project=0)


if __name__ == "__main__":
    unittest.main()
