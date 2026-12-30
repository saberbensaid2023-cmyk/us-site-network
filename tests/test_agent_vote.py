import unittest
from scripts.agent_vote import aggregate, weighted_score

def nomination(project_id, title, score=8):
    keys = ["user_pain", "search_demand", "serp_opportunity", "competitor_gap",
            "usefulness", "ad_fit", "feasibility", "trust_safety"]
    return {
        "project_id": project_id, "project_title": title,
        "confidence": "medium",
        "scores": {k: score for k in keys},
        "evidence": [{"url": "https://example.com/evidence", "claim": "Example evidence"}],
        "unknowns": [], "risks": []
    }

class AgentVoteTests(unittest.TestCase):
    def test_weighted_score_is_out_of_100(self):
        self.assertEqual(weighted_score({k: 10 for k in [
            "user_pain", "search_demand", "serp_opportunity", "competitor_gap",
            "usefulness", "ad_fit", "feasibility", "trust_safety"]}), 100)

    def test_counts_unique_agents_and_ranks_by_votes(self):
        data = {"ballots": [
            {"agent_id": "a1", "nominations": [nomination("p1", "Project One")]},
            {"agent_id": "a2", "nominations": [nomination("p1", "Project One"), nomination("p2", "Project Two")]},
            {"agent_id": "a3", "nominations": [nomination("p2", "Project Two")]}
        ]}
        result = aggregate(data)
        self.assertEqual(result["valid_ballot_count"], 3)
        self.assertEqual(result["results"][0]["project_id"], "p1")
        self.assertEqual(result["results"][0]["nomination_share_percent"], 66.67)

    def test_duplicate_agent_is_rejected(self):
        data = {"ballots": [
            {"agent_id": "same", "nominations": [nomination("p1", "Project One")]},
            {"agent_id": "same", "nominations": [nomination("p2", "Project Two")]}
        ]}
        result = aggregate(data)
        self.assertEqual(result["valid_ballot_count"], 1)
        self.assertTrue(any("duplicate agent_id" in e for e in result["invalid_or_duplicate_errors"]))

    def test_invalid_missing_evidence_is_rejected(self):
        n = nomination("p1", "Project One")
        n["evidence"] = []
        result = aggregate({"ballots": [{"agent_id": "a1", "nominations": [n]}]})
        self.assertEqual(result["valid_ballot_count"], 0)
        self.assertTrue(result["invalid_or_duplicate_errors"])

if __name__ == "__main__":
    unittest.main()
