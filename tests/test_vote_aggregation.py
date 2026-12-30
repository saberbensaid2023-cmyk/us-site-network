"""Tests for independent ballot validation and ranking."""
import importlib.util
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "aggregate_votes.py"
SPEC = importlib.util.spec_from_file_location("aggregate_votes", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def ballot(agent, project, score=8, confidence="high"):
    return {
        "agent_id": agent,
        "nominations": [{
            "project_id": project,
            "scores": {key: score for key in MODULE.WEIGHTS},
            "confidence": confidence,
            "top10_probability_pct": 65,
            "top3_probability_pct": 20,
            "evidence": ["https://example.com/evidence"],
        }],
    }


class VoteAggregationTests(unittest.TestCase):
    def test_exact_project_share_and_score(self):
        report = MODULE.aggregate([ballot("a", "project-x"), ballot("b", "project-x", 6)])
        row = report["ranked_projects"][0]
        self.assertEqual(row["first_choice_share_pct"], 100)
        self.assertEqual(row["median_weighted_score"], 70)
        self.assertEqual(row["unique_evidence_urls"], 1)

    def test_duplicate_agent_is_rejected(self):
        errors = MODULE.validate_ballots([ballot("same", "x"), ballot("same", "y")])
        self.assertTrue(any("duplicate agent_id" in error for error in errors))

    def test_missing_evidence_is_rejected(self):
        item = ballot("a", "x")
        item["nominations"][0]["evidence"] = []
        self.assertTrue(any("evidence URL" in error for error in MODULE.validate_ballots([item])))

    def test_more_than_ten_nominations_is_rejected(self):
        item = ballot("a", "x")
        item["nominations"] *= 11
        self.assertTrue(any("1 to 10 ranked projects" in error for error in MODULE.validate_ballots([item])))

    def test_weighted_dimensions_must_be_complete_and_bounded(self):
        item = ballot("a", "x")
        item["nominations"][0]["scores"]["demand"] = 11
        self.assertTrue(any("demand" in error for error in MODULE.validate_ballots([item])))

    def test_google_ranking_probability_is_aggregated(self):\n        report = MODULE.aggregate([ballot("a", "project-x"), ballot("b", "project-x")])\n        row = report["ranked_projects"][0]\n        self.assertEqual(row["median_top10_probability_pct"], 65)\n        self.assertEqual(row["median_top3_probability_pct"], 20)\n\n    def test_top3_probability_cannot_exceed_top10(self):\n        item = ballot("a", "x")\n        item["nominations"][0]["top3_probability_pct"] = 80\n        self.assertTrue(any("top3 probability cannot exceed top10" in error for error in MODULE.validate_ballots([item])))\n\n    def test_top_three_share_is_distinct_from_first_choice(self):
        first = ballot("a", "x")
        second = {"agent_id": "b", "nominations": [
            {**ballot("b", "y")["nominations"][0]},
            {**ballot("b", "x")["nominations"][0]},
        ]}
        report = MODULE.aggregate([first, second])
        row = next(item for item in report["ranked_projects"] if item["project_id"] == "x")
        self.assertEqual(row["first_choice_votes"], 1)
        self.assertEqual(row["top_three_votes"], 2)


if __name__ == "__main__":
    unittest.main()
