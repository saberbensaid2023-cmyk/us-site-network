"""Tests for independent ballot validation and ranking."""
import importlib.util
import json
import sys
import unittest
from datetime import date
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "aggregate_votes.py"
SPEC = importlib.util.spec_from_file_location("aggregate_votes", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)
sys.path.insert(0, str(SCRIPT.parent))
REVIEW_SPEC = importlib.util.spec_from_file_location("build_evidence_review", SCRIPT.parent / "build_evidence_review.py")
REVIEW = importlib.util.module_from_spec(REVIEW_SPEC)
REVIEW_SPEC.loader.exec_module(REVIEW)
FINALIZE_SPEC = importlib.util.spec_from_file_location("finalize_evidence_review", SCRIPT.parent / "finalize_evidence_review.py")
FINALIZE = importlib.util.module_from_spec(FINALIZE_SPEC)
FINALIZE_SPEC.loader.exec_module(FINALIZE)


def evidence_record(url, claim="This source supports a specific, dated research claim for this project.", accessed_on="2026-12-30", source_type="secondary", evidence_kind="observed", evidence_role="other", collection_method="other", **extra):
    return {"url": url, "accessed_on": accessed_on, "claim": claim, "source_type": source_type, "evidence_kind": evidence_kind, "evidence_role": evidence_role, "collection_method": collection_method, **extra}


def ballot(agent, project, score=8, confidence="high"):
    return {
        "agent_id": agent,
        "nominations": [{
            "project_id": project,
            "scores": {key: score for key in MODULE.WEIGHTS},
            "confidence": confidence,
            "top10_probability_pct": 65,
            "top3_probability_pct": 20,
            "top10_probability_low_pct": 40,
            "top10_probability_high_pct": 80,
            "top3_probability_low_pct": 10,
            "top3_probability_high_pct": 30,
            "query_cluster": ["exact query one", "exact query two", "exact query three"],
            "forecast_rationale": "A concise evidence-backed rationale explaining current SERP weaknesses and the proposed page advantage.",
            "evidence": [evidence_record("https://example.com/evidence")],
        }],
    }



def aggregate_for_test(ballots):
    sources = []
    for item in ballots:
        for nomination in item["nominations"]:
            for record in nomination["evidence"]:
                sources.append({
                    "url": MODULE.normalize_evidence_url(record["url"]),
                    "review_status": "approved",
                    "review_decision": "approved",
                    "reviewer": "test-reviewer",
                    "reviewed_on": "2026-12-30",
                    "review_rationale": "Test fixture records an explicit human-review decision for this synthetic source.",
                    "review_checks": {
                        "page_reachable_and_correct_destination": "pass",
                        "page_content_supports_each_linked_claim": "pass",
                        "publication_or_data_date_checked": "pass",
                        "us_market_relevance_confirmed": "pass",
                        "source_type_confirmed": "pass",
                        "google_serp_claim_verified_if_applicable": "pass" if record["evidence_role"] == "google_serp" else "not_applicable",
                    },
                    "citations": [{
                        "agent_id": item["agent_id"],
                        "project_id": nomination["project_id"],
                        "claim": record["claim"],
                        "evidence_role": record["evidence_role"],
                        "collection_method": record["collection_method"],
                        **{key: record[key] for key in ("serp_query", "serp_position", "serp_country", "serp_language", "serp_observed_on", "serp_capture") if key in record},
                        "claim_review_status": "approved",
                        "us_market_relevance_status": "pass",
                    }],
                })
    approval = {"review_status": "human_review_approved", "sources": sources}
    return MODULE.aggregate(ballots, approval)


class VoteAggregationTests(unittest.TestCase):


    def test_report_exposes_evidence_strength_and_diversity_without_conflating_them_with_votes(self):
        item = ballot("agent-a", "project-evidence")
        item["nominations"][0]["evidence"] = [
            evidence_record("https://primary.example/data", source_type="primary", evidence_kind="observed"),
            evidence_record("https://secondary.example/report", source_type="secondary", evidence_kind="estimate"),
            evidence_record("https://secondary.example/hypothesis", source_type="secondary", evidence_kind="hypothesis"),
        ]
        result = aggregate_for_test([item])["ranked_projects"][0]
        self.assertEqual(result["source_type_counts"], {"primary": 1, "secondary": 2})
        self.assertEqual(result["evidence_kind_counts"], {"observed": 1, "estimate": 1, "hypothesis": 1})
        self.assertEqual(result["primary_source_citation_share_pct"], 33.33)
        self.assertEqual(result["observed_claim_share_pct"], 33.33)
        self.assertEqual(result["unique_primary_evidence_domains"], 1)
        self.assertEqual(result["unique_observed_evidence_domains"], 1)
        self.assertEqual(result["first_choice_votes"], 1)



    def test_serp_capture_is_required_only_for_google_serp_evidence(self):
        root = Path(__file__).resolve().parents[1]
        schema = json.loads((root / "research/agent-ballot.schema.json").read_text(encoding="utf-8"))
        evidence_schema = schema["properties"]["nominations"]["items"]["properties"]["evidence"]["items"]
        self.assertNotIn("serp_capture", evidence_schema["required"])
        serp_rule = next(rule for rule in evidence_schema["allOf"] if rule.get("if", {}).get("properties", {}).get("evidence_role", {}).get("const") == "google_serp")
        self.assertIn("serp_capture", serp_rule["then"]["required"])

    def test_manual_google_serp_ballot_rejects_missing_capture(self):
        item = ballot("serp-agent", "serp-project")
        item["nominations"][0]["evidence"] = [evidence_record(
            "https://competitor.example/tool", evidence_role="google_serp",
            collection_method="manual_google_check", serp_query="exact query",
            serp_position=2, serp_country="US", serp_language="en-US", serp_observed_on="2026-12-30")]
        errors = MODULE.validate_ballots([item])
        self.assertTrue(any("private capture manifest" in error for error in errors))


    def test_serp_capture_manifest_must_match_the_reviewed_ballot_exactly(self):
        item = ballot("serp-agent", "serp-project")
        item["nominations"][0]["evidence"] = [evidence_record(
            "https://competitor.example/tool", evidence_role="google_serp",
            collection_method="manual_google_check", serp_query="exact query",
            serp_position=2, serp_country="US", serp_language="en-US", serp_observed_on="2026-12-30",
            serp_capture={"sha256":"a"*64,"relative_path":"captures/query.png",
                "captured_at_utc":"2026-12-30T10:00:00Z",
                "capture_method":"manual_browser_screenshot","media_type":"image/png"})]
        queue = REVIEW.build_review_queue([item], date(2026, 12, 30))
        source = queue["sources"][0]
        source["review_status"] = "approved"
        source["review_decision"] = "approved"
        source["reviewer"] = "reviewer"
        source["reviewed_on"] = "2026-12-30"
        source["review_rationale"] = "Inspected the exact result, source page, and archived screenshot."
        for key in source["review_checks"]:
            source["review_checks"][key] = "pass"
        source["citations"][0]["claim_review_status"] = "approved"
        source["citations"][0]["us_market_relevance_status"] = "pass"
        source["citations"][0]["serp_capture"]["relative_path"] = "captures/changed.png"
        errors = MODULE.validate_evidence_approval([item], {
            "review_status": "human_review_approved", "sources": [source]})
        self.assertTrue(any("unapproved or unmatched evidence claim" in error for error in errors))

    def test_serp_capture_timestamp_must_include_timezone(self):
        item = ballot("serp-agent", "serp-project")
        item["nominations"][0]["evidence"] = [evidence_record(
            "https://competitor.example/tool", evidence_role="google_serp",
            collection_method="manual_google_check", serp_query="exact query",
            serp_position=2, serp_country="US", serp_language="en-US", serp_observed_on="2026-12-30",
            serp_capture={"sha256":"a"*64,"relative_path":"captures/query.png",
                "captured_at_utc":"2026-12-30T10:00:00",
                "capture_method":"manual_browser_screenshot","media_type":"image/png"})]
        errors = MODULE.validate_ballots([item])
        self.assertTrue(any("with timezone" in error for error in errors))

    def test_google_serp_evidence_requires_manual_us_organic_result_metadata(self):
        item = ballot("serp-agent", "serp-project")
        item["nominations"][0]["evidence"] = [evidence_record(
            "https://competitor.example/tool",
            evidence_role="google_serp",
            collection_method="manual_google_check",
            serp_query="best niche calculator",
            serp_position=4,
            serp_country="US",
            serp_language="en-US",
            serp_observed_on="2026-12-30",
            serp_capture={"sha256":"a"*64,"relative_path":"captures/query.png","captured_at_utc":"2026-12-30T10:00:00Z","capture_method":"manual_browser_screenshot","media_type":"image/png"},
        )]
        self.assertEqual(MODULE.validate_ballots([item]), [])
        report = REVIEW.build_review_queue([item], date(2026, 12, 30))
        source = report["sources"][0]
        self.assertTrue(source["has_google_serp_claim"])
        self.assertEqual(source["review_checks"]["google_serp_claim_verified_if_applicable"], "pending")
        self.assertEqual(source["citations"][0]["serp_position"], 4)

    def test_google_serp_evidence_rejects_estimates_or_non_us_settings(self):
        item = ballot("serp-agent", "serp-project")
        item["nominations"][0]["evidence"] = [evidence_record(
            "https://competitor.example/tool",
            evidence_kind="estimate",
            evidence_role="google_serp",
            collection_method="seo_tool",
            serp_query="best niche calculator",
            serp_position=4,
            serp_country="UK",
            serp_language="en-GB",
            serp_observed_on="2026-12-30",
            serp_capture={"sha256":"a"*64,"relative_path":"captures/query.png","captured_at_utc":"2026-12-30T10:00:00Z","capture_method":"manual_browser_screenshot","media_type":"image/png"},
        )]
        errors = MODULE.validate_ballots([item])
        self.assertTrue(any("observed manual Google check" in error for error in errors))
        self.assertTrue(any("US and en-US" in error for error in errors))


    def test_report_separates_manual_google_serp_observations_from_seo_estimates(self):
        item = ballot("agent-a", "project-serp-audit")
        item["nominations"][0]["evidence"] = [
            evidence_record("https://ranked.example/page", evidence_role="google_serp",
                collection_method="manual_google_check", serp_query="exact US query",
                serp_position=3, serp_country="US", serp_language="en-US", serp_observed_on="2026-12-30",
                serp_capture={"sha256":"a"*64,"relative_path":"captures/query.png","captured_at_utc":"2026-12-30T10:00:00Z","capture_method":"manual_browser_screenshot","media_type":"image/png"}),
            evidence_record("https://seo-tool.example/metrics", evidence_kind="estimate",
                evidence_role="search_demand", collection_method="seo_tool"),
        ]
        row = aggregate_for_test([item])["ranked_projects"][0]
        self.assertEqual(row["manual_google_serp_observations"], 1)
        self.assertEqual(row["unique_google_serp_queries"], 1)
        self.assertEqual(row["seo_tool_estimate_citations"], 1)
        self.assertEqual(row["evidence_role_counts"], {"google_serp": 1, "search_demand": 1})

    def test_serp_claim_cannot_be_approved_as_not_applicable(self):
        item = ballot("serp-agent", "serp-project")
        item["nominations"][0]["evidence"] = [evidence_record(
            "https://competitor.example/tool", evidence_role="google_serp",
            collection_method="manual_google_check", serp_query="exact query",
            serp_position=2, serp_country="US", serp_language="en-US", serp_observed_on="2026-12-30",
            serp_capture={"sha256":"a"*64,"relative_path":"captures/query.png","captured_at_utc":"2026-12-30T10:00:00Z","capture_method":"manual_browser_screenshot","media_type":"image/png"})]
        queue = REVIEW.build_review_queue([item], date(2026, 12, 30))
        source = queue["sources"][0]
        source["review_status"] = "approved"
        source["review_decision"] = "approved"
        source["reviewer"] = "reviewer"
        source["reviewed_on"] = "2026-12-30"
        source["review_rationale"] = "Checked the actual Google results page and confirmed this query and ranking URL."
        for key in source["review_checks"]:
            source["review_checks"][key] = "pass"
        source["review_checks"]["google_serp_claim_verified_if_applicable"] = "not_applicable"
        source["citations"][0]["claim_review_status"] = "approved"
        source["citations"][0]["us_market_relevance_status"] = "pass"
        errors = FINALIZE.review_errors(queue)
        self.assertTrue(any("Google SERP review must be pass" in error for error in errors))

    def test_final_ranking_refuses_to_run_without_approved_evidence(self):
        item = ballot("a", "project-x")
        with self.assertRaisesRegex(ValueError, "approved evidence review is required"):
            MODULE.aggregate([item])

    def test_final_ranking_rejects_review_for_different_claim_or_agent(self):
        item = ballot("a", "project-x")
        approval = {
            "review_status": "human_review_approved",
            "sources": [{
                "url": "https://example.com/evidence",
                "review_status": "approved",
                "review_decision": "approved",
                "review_checks": {
                    "page_reachable_and_correct_destination": "pass",
                    "publication_or_data_date_checked": "pass",
                    "us_market_relevance_confirmed": "pass",
                    "source_type_confirmed": "pass",
                    "google_serp_claim_verified_if_applicable": "not_applicable",
                },
                "citations": [{
                    "agent_id": "someone-else",
                    "project_id": "project-x",
                    "claim": "This source supports a specific, dated research claim for this project.",
                    "claim_review_status": "approved",
                    "us_market_relevance_status": "pass",
                }],
            }],
        }
        errors = MODULE.validate_evidence_approval([item], approval)
        self.assertEqual(len(errors), 1)
        self.assertIn("unapproved or unmatched evidence claim", errors[0])

    def test_exact_project_share_and_score(self):
        report = aggregate_for_test([ballot("a", "project-x"), ballot("b", "project-x", 6)])
        row = report["ranked_projects"][0]
        self.assertEqual(row["first_choice_share_pct"], 100)
        self.assertEqual(row["median_weighted_score"], 70)
        self.assertEqual(row["unique_evidence_urls"], 1)

    def test_ballot_must_be_an_object(self):
        self.assertTrue(any("ballot must be an object" in error for error in MODULE.validate_ballots(["not-a-ballot"])))

    def test_weight_dimensions_total_100(self):
        self.assertEqual(sum(MODULE.WEIGHTS.values()), 100)

    def test_all_research_schemas_are_valid_json(self):
        root = Path(__file__).resolve().parents[1]
        for path in [root / "research/agent-ballot.schema.json", root / "schemas/agent-job.schema.json", root / "schemas/campaign-manifest.schema.json"]:
            with self.subTest(path=path.name):
                self.assertIsInstance(json.loads(path.read_text(encoding="utf-8")), dict)

    def test_duplicate_agent_is_rejected(self):
        errors = MODULE.validate_ballots([ballot("same", "x"), ballot("same", "y")])
        self.assertTrue(any("duplicate agent_id" in error for error in errors))

    def test_evidence_requires_valid_access_date_and_claim_metadata(self):
        item = ballot("a", "x")
        item["nominations"][0]["evidence"] = [{
            "url": "https://example.com/source",
            "accessed_on": "30-12-2026",
            "claim": "too short",
            "source_type": "unknown",
            "evidence_kind": "fact"
        }]
        errors = MODULE.validate_ballots([item])
        self.assertTrue(any("ISO date" in error for error in errors))
        self.assertTrue(any("at least 20 characters" in error for error in errors))
        self.assertTrue(any("source_type" in error for error in errors))
        self.assertTrue(any("evidence_kind" in error for error in errors))

    def test_missing_evidence_is_rejected(self):
        item = ballot("a", "x")
        item["nominations"][0]["evidence"] = []
        self.assertTrue(any("evidence URL" in error for error in MODULE.validate_ballots([item])))

    def test_more_than_ten_nominations_is_rejected(self):
        item = ballot("a", "x")
        item["nominations"] *= 11
        self.assertTrue(any("1 to 10 ranked projects" in error for error in MODULE.validate_ballots([item])))

    def test_ten_ranked_projects_are_accepted_and_rank_is_reported(self):
        item = ballot("a", "project-0")
        item["nominations"] = []
        for index in range(10):
            nomination = ballot("a", f"project-{index}")["nominations"][0]
            nomination["top10_probability_pct"] = 90 - index * 5
            nomination["top3_probability_pct"] = 30 - index * 2
            nomination["top10_probability_low_pct"] = max(0, nomination["top10_probability_pct"] - 10)
            nomination["top10_probability_high_pct"] = min(100, nomination["top10_probability_pct"] + 10)
            nomination["top3_probability_low_pct"] = max(0, nomination["top3_probability_pct"] - 5)
            nomination["top3_probability_high_pct"] = min(100, nomination["top3_probability_pct"] + 5)
            item["nominations"].append(nomination)
        report = aggregate_for_test([item])
        self.assertEqual(report["unique_projects"], 10)
        self.assertEqual(report["ranked_projects"][0]["project_id"], "project-0")
        self.assertEqual(report["ranked_projects"][0]["median_agent_rank"], 1)

    def test_schema_and_example_ballot_are_valid_json(self):
        root = Path(__file__).resolve().parents[1]
        schema = json.loads((root / "research/agent-ballot.schema.json").read_text(encoding="utf-8"))
        example = json.loads((root / "research/agent-ballots.example.json").read_text(encoding="utf-8"))
        self.assertEqual(schema["properties"]["nominations"]["maxItems"], 10)
        self.assertEqual(MODULE.validate_ballots(example), [])

    def test_weighted_dimensions_must_be_complete_and_bounded(self):
        item = ballot("a", "x")
        item["nominations"][0]["scores"]["demand"] = 11
        self.assertTrue(any("demand" in error for error in MODULE.validate_ballots([item])))

    def test_google_ranking_probability_is_aggregated(self):
        report = aggregate_for_test([ballot("a", "project-x"), ballot("b", "project-x")])
        row = report["ranked_projects"][0]
        self.assertEqual(row["median_top10_probability_pct"], 65)
        self.assertEqual(row["median_top3_probability_pct"], 20)
        self.assertEqual(row["median_top10_low_pct"], 40)
        self.assertEqual(row["median_top10_high_pct"], 80)

    def test_probability_ranges_must_contain_base_estimate(self):
        item = ballot("a", "x")
        item["nominations"][0]["top10_probability_low_pct"] = 70
        self.assertTrue(any("must lie within its low/high range" in error for error in MODULE.validate_ballots([item])))

    def test_top3_probability_cannot_exceed_top10(self):
        item = ballot("a", "x")
        item["nominations"][0]["top3_probability_pct"] = 80
        self.assertTrue(any("top3 probability cannot exceed top10" in error for error in MODULE.validate_ballots([item])))


    def test_evidence_url_variants_are_normalized_and_overlap_counted(self):
        first = ballot("a", "project-x")
        second = ballot("b", "project-x")
        first["nominations"][0]["evidence"] = [evidence_record("https://Example.com/report?utm_source=agent#section")]
        second["nominations"][0]["evidence"] = [evidence_record("https://example.com/report")]
        row = aggregate_for_test([first, second])["ranked_projects"][0]
        self.assertEqual(row["unique_evidence_urls"], 1)
        self.assertEqual(row["unique_evidence_domains"], 1)
        self.assertEqual(row["reused_evidence_urls"], 1)
        self.assertEqual(list(row["evidence_url_use_counts"].values()), [2])

    def test_exact_shared_evidence_urls_report_agent_overlap(self):
        first = ballot("a", "project-x")
        second = ballot("b", "project-x")
        first["nominations"][0]["evidence"] = [evidence_record("https://Example.com/shared?utm_source=one#part")]
        second["nominations"][0]["evidence"] = [evidence_record("https://example.com/shared")]
        row = aggregate_for_test([first, second])["ranked_projects"][0]
        self.assertEqual(row["shared_evidence_url_count"], 1)
        self.assertEqual(row["max_agent_share_on_one_url_pct"], 100.0)
        self.assertEqual(row["shared_evidence_url_details"][0]["agents"], ["a", "b"])

    def test_non_overlapping_evidence_urls_have_no_shared_url_flag(self):
        first = ballot("a", "project-x")
        second = ballot("b", "project-x")
        first["nominations"][0]["evidence"] = [evidence_record("https://one.example/report")]
        second["nominations"][0]["evidence"] = [evidence_record("https://two.example/report")]
        row = aggregate_for_test([first, second])["ranked_projects"][0]
        self.assertEqual(row["shared_evidence_url_count"], 0)
        self.assertEqual(row["shared_evidence_url_details"], [])

    def test_evidence_diversity_reports_exclusive_sources_and_duplicate_rate(self):
        first = ballot("a", "project-x")
        second = ballot("b", "project-x")
        third = ballot("c", "project-x")
        first["nominations"][0]["evidence"] = [
            evidence_record("https://shared.example/report"), evidence_record("https://unique-a.example/report")
        ]
        second["nominations"][0]["evidence"] = [evidence_record("https://shared.example/report")]
        third["nominations"][0]["evidence"] = [evidence_record("https://unique-c.example/report")]
        row = aggregate_for_test([first, second, third])["ranked_projects"][0]
        self.assertEqual(row["total_evidence_citations"], 4)
        self.assertEqual(row["unique_evidence_urls"], 3)
        self.assertEqual(row["evidence_url_duplicate_citation_rate_pct"], 25.0)
        self.assertEqual(row["agents_with_at_least_one_exclusive_url"], 2)
        self.assertEqual(row["agents_with_exclusive_url_share_pct"], 66.67)

    def test_evidence_normalization_preserves_distinct_query_parameters(self):
        a = MODULE.normalize_evidence_url("https://example.com/tool?mode=roof&utm_campaign=x#top")
        b = MODULE.normalize_evidence_url("https://example.com/tool?mode=deck")
        self.assertNotEqual(a, b)


    def test_malformed_evidence_port_is_rejected_without_crashing(self):
        item = ballot("a", "project-x")
        item["nominations"][0]["evidence"] = [evidence_record("https://example.com:notaport/path")]
        errors = MODULE.validate_ballots([item])
        self.assertTrue(any("url must be a valid http(s) URL" in error for error in errors))


    def test_cross_agent_shared_domains_are_reported(self):
        first = ballot("a", "project-x")
        second = ballot("b", "project-x")
        first["nominations"][0]["evidence"] = [evidence_record("https://source-one.example/report")]
        second["nominations"][0]["evidence"] = [evidence_record("https://source-one.example/another-report")]
        row = aggregate_for_test([first, second])["ranked_projects"][0]
        self.assertEqual(row["shared_evidence_domains"], 1)
        self.assertEqual(row["single_agent_evidence_domains"], 0)
        self.assertEqual(row["max_agent_share_on_one_domain_pct"], 100.0)

    def test_distinct_domains_are_not_flagged_as_shared(self):
        first = ballot("a", "project-x")
        second = ballot("b", "project-x")
        first["nominations"][0]["evidence"] = [evidence_record("https://source-one.example/report")]
        second["nominations"][0]["evidence"] = [evidence_record("https://source-two.example/report")]
        row = aggregate_for_test([first, second])["ranked_projects"][0]
        self.assertEqual(row["shared_evidence_domains"], 0)
        self.assertEqual(row["single_agent_evidence_domains"], 2)
        self.assertEqual(row["max_agent_share_on_one_domain_pct"], 50.0)

    def test_top_three_share_is_distinct_from_first_choice(self):
        first = ballot("a", "x")
        second = {"agent_id": "b", "nominations": [
            {**ballot("b", "y")["nominations"][0]},
            {**ballot("b", "x")["nominations"][0]},
        ]}
        report = aggregate_for_test([first, second])
        row = next(item for item in report["ranked_projects"] if item["project_id"] == "x")
        self.assertEqual(row["first_choice_votes"], 1)
        self.assertEqual(row["top_three_votes"], 2)



class EvidenceReviewQueueTests(unittest.TestCase):
    def test_queue_groups_same_url_but_preserves_each_claim(self):
        first = ballot("agent-a", "project-a")
        second = ballot("agent-b", "project-b")
        first["nominations"][0]["evidence"] = [evidence_record("https://Example.com/source?utm_campaign=x#part", claim="The source reports a dated US demand estimate for this query.")]
        second["nominations"][0]["evidence"] = [evidence_record("https://example.com/source", claim="The same page documents a competing tool feature in the market.")]
        report = REVIEW.build_review_queue([first, second], date(2026, 12, 30))
        self.assertEqual(report["source_count"], 1)
        self.assertEqual(report["citation_count"], 2)
        source = report["sources"][0]
        self.assertEqual(source["distinct_agents"], ["agent-a", "agent-b"])
        self.assertEqual(len(source["citations"]), 2)
        self.assertEqual(source["review_decision"], "pending")
        self.assertEqual(source["review_checks"]["page_content_supports_each_linked_claim"], "pending")

    def test_queue_flags_old_and_future_access_dates_without_calling_them_verified(self):
        old = ballot("agent-a", "project-a")
        future = ballot("agent-b", "project-b")
        old["nominations"][0]["evidence"] = [evidence_record("https://old.example/data", accessed_on="2024-12-01")]
        future["nominations"][0]["evidence"] = [evidence_record("https://future.example/data", accessed_on="2027-01-01")]
        report = REVIEW.build_review_queue([old, future], date(2026, 12, 30), stale_after_days=365)
        flags = [source["citations"][0] for source in report["sources"]]
        self.assertEqual(report["stale_access_citations"], 1)
        self.assertEqual(report["future_access_date_citations"], 1)
        self.assertTrue(any(item["stale_access_flag"] for item in flags))
        self.assertTrue(any(item["future_access_date_flag"] for item in flags))
        self.assertIn("not automated fact-checking", report["warning"])


    def test_finalizer_accepts_only_fully_approved_human_review(self):
        report = REVIEW.build_review_queue([ballot("agent-a", "project-a")], date(2026, 12, 30))
        source = report["sources"][0]
        source["review_status"] = "approved"
        source["review_decision"] = "approved"
        source["reviewer"] = "reviewer-1"
        source["reviewed_on"] = "2026-12-30"
        source["review_rationale"] = "Inspected the cited page and confirmed the linked statement against the visible source data."
        for key in source["review_checks"]:
            source["review_checks"][key] = "pass"
        source["review_checks"]["google_serp_claim_verified_if_applicable"] = "not_applicable"
        source["citations"][0]["claim_review_status"] = "approved"
        source["citations"][0]["us_market_relevance_status"] = "pass"
        self.assertEqual(FINALIZE.review_errors(report), [])

    def test_finalizer_rejects_pending_claims_and_unverified_sources(self):
        report = REVIEW.build_review_queue([ballot("agent-a", "project-a")], date(2026, 12, 30))
        errors = FINALIZE.review_errors(report)
        self.assertTrue(any("source review is not approved" in error for error in errors))
        self.assertTrue(any("claim_review_status must be approved" in error for error in errors))
        self.assertTrue(any("us_market_relevance_status must be pass" in error for error in errors))

    def test_queue_rejects_invalid_ballots(self):
        item = ballot("agent-a", "project-a")
        item["nominations"][0]["evidence"] = []
        with self.assertRaises(ValueError):
            REVIEW.build_review_queue([item], date(2026, 12, 30))


if __name__ == "__main__":
    unittest.main()
