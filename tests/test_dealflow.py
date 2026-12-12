"""Comprehensive tests for DealFlow dataset, intake, trust, strict matching, and benchmarks."""

from __future__ import annotations

import unittest

from data.companies import get_initial_companies
from engine.analytics import get_timeframe_analytics, merge_similar_matches
from engine.benchmarks import run_benchmarks
from engine.chatbot import get_mode_suggestions, respond_to_chat
from engine.intake import parse_plain_language
from engine.matcher import find_matches
from engine.trust import compute_trust_score
from server import DealFlowStore


class DealFlowEngineTests(unittest.TestCase):
    def setUp(self) -> None:
        self.companies = get_initial_companies()
        self.by_id = {c["id"]: c for c in self.companies}

    def test_dataset_has_over_100_companies_and_seed_intact(self) -> None:
        self.assertGreaterEqual(len(self.companies), 100)
        self.assertEqual(self.by_id["c001"]["name"], "Sharma Foods")
        self.assertEqual(self.by_id["c002"]["name"], "Narmada Flexipack")
        self.assertEqual(self.by_id["c003"]["name"], "Coastal Pack Solutions")
        self.assertEqual(self.by_id["c004"]["name"], "Malwa Crunch")

    def test_sharma_foods_plain_language_intake(self) -> None:
        text = (
            "We need 20,000 food-safe printed pouches every month, delivered in Madhya Pradesh. "
            "Budget ₹2.5 to ₹4 per pouch. We also have 8 tonnes per month spare capacity for "
            "contract manufacturing of namkeen and snacks."
        )
        parsed = parse_plain_language(text)
        need = parsed["need"]
        offer = parsed["offer"]
        self.assertIsNotNone(need)
        self.assertEqual(need["category"], "printed_food_pouches")
        self.assertEqual(need["quantity_value"], 20000)
        self.assertEqual(need["delivery_region"], "Madhya Pradesh")
        self.assertIn("FSSAI", need["required_certifications"])
        self.assertEqual(need["budget_min"], 2.5)
        self.assertEqual(need["budget_max"], 4.0)
        self.assertIsNotNone(offer)
        self.assertEqual(offer["category"], "contract_manufacturing_snacks")

    def test_strict_hard_requirements_exclude_coastal_pack(self) -> None:
        sharma = self.by_id["c001"]
        res = find_matches(sharma, self.companies, filters={"direction": "suppliers"}, include_company_needs=True)
        qual_ids = [m["company_id"] for m in res["qualified_matches"]]
        excl_map = {e["company_id"]: e for e in res["excluded_candidates"]}

        # Narmada Flexipack qualifies and ranks #1
        self.assertIn("c002", qual_ids)
        self.assertEqual(qual_ids[0], "c002")

        # Coastal Pack Solutions (c003), Konkan Flexibles (c012), Doaba (c013), Kaveri (c014) MUST be excluded
        for bad_id in ("c003", "c012", "c013", "c014"):
            self.assertNotIn(bad_id, qual_ids)
            self.assertIn(bad_id, excl_map)
            self.assertTrue(len(excl_map[bad_id]["failed_checks"]) >= 1)

    def test_reverse_capacity_matching_finds_malwa_crunch(self) -> None:
        sharma = self.by_id["c001"]
        res = find_matches(sharma, self.companies, filters={"direction": "buyers"})
        buyer_ids = [m["company_id"] for m in res["qualified_matches"]]
        self.assertIn("c004", buyer_ids)  # Malwa Crunch
        self.assertIn("c015", buyer_ids)  # Betwa Bites D2C

    def test_trust_score_verifiable(self) -> None:
        narmada = self.by_id["c002"]
        trust = compute_trust_score(narmada)
        self.assertGreaterEqual(trust["score"], 85)
        self.assertEqual(len(trust["signals"]), 5)

    def test_benchmarks_20_searches_and_20_intakes(self) -> None:
        bench = run_benchmarks(self.companies)
        summary = bench["summary"]
        self.assertEqual(summary["hard_requirement_accuracy_pct"], 100.0)
        self.assertGreaterEqual(summary["top_five_match_accuracy_pct"], 95.0)
        self.assertGreaterEqual(summary["intake_field_accuracy_pct"], 95.0)

    def test_store_connection_request_and_recipient_accept_flow(self) -> None:
        store = DealFlowStore()
        boot = store.get_bootstrap()
        self.assertEqual(boot["active_company"]["id"], "c001")

        # Send request from Sharma Foods -> Narmada Flexipack
        created = store.create_request(
            {
                "to_company_id": "c002",
                "direction": "fulfills_need",
                "match_score": 96,
                "matched_summary": "Food-grade printed pouches ↔ Flexible laminate pouches",
                "passed_requirements": ["Delivery Region: Madhya Pradesh", "Certifications: FSSAI"],
                "why_matched": "Ranked #1 for MP food-grade pouches",
                "message": "Hi Narmada Flexipack, let's discuss 20,000 pouches/month.",
            }
        )
        req_id = created["request"]["id"]

        # Switch to Narmada Flexipack and verify recipient sees request + why matched
        narmada_view = store.switch_active_company("c002")
        recv_ids = [r["id"] for r in narmada_view["requests"]["received"]]
        self.assertIn(req_id, recv_ids)

        # Accept request -> creates Deal
        resp = store.respond_request(req_id, {"action": "accept", "reply_note": "Happy to send samples!"})
        self.assertEqual(resp["request"]["status"], "accepted")
        deals = resp["bootstrap"]["deals"]
        self.assertTrue(any(d.get("source_request_id") == req_id for d in deals))

    def test_mode_suggestions_and_chatbot_responses(self) -> None:
        sharma = self.by_id["c001"]
        mres = find_matches(sharma, self.companies, filters={"direction": "all"})
        for mode in ("all", "buyer", "seller", "collaborator"):
            sugg = get_mode_suggestions(sharma, mode, mres)
            self.assertEqual(sugg["mode"], mode)
            self.assertGreaterEqual(len(sugg["chips"]), 3)

        # Chatbot answers excluded companies question
        r_excl = respond_to_chat("Why were suppliers excluded?", sharma, self.companies, mode="buyer")
        self.assertIn("Coastal Pack Solutions", r_excl["reply"])

        # Chatbot answers plain-language need query
        r_plain = respond_to_chat("We need 20,000 food-safe pouches in Madhya Pradesh", sharma, self.companies, mode="buyer")
        self.assertIsNotNone(r_plain.get("parsed_intake"))
        self.assertGreaterEqual(len(r_plain["matches"]), 1)

        # Chatbot answers seller capacity buyers
        r_cap = respond_to_chat("Who needs my spare capacity?", sharma, self.companies, mode="seller")
        self.assertGreaterEqual(len(r_cap["matches"]), 1)

    def test_timeframe_analytics_and_one_click_merge(self) -> None:
        sharma = self.by_id["c001"]
        for tf, exp_len in (("week", 7), ("month", 4), ("year", 12)):
            res = get_timeframe_analytics(sharma, [], tf)
            self.assertEqual(len(res["series"]), exp_len)
            self.assertGreater(res["summary"]["added_profit_inr"], res["summary"]["downflow_inr"])

        mres = find_matches(sharma, self.companies, filters={"direction": "all"})
        merged = merge_similar_matches(mres["qualified_matches"], self.companies)
        self.assertLessEqual(merged["merged_cluster_count"], merged["original_match_count"])
        self.assertGreaterEqual(merged["merged_cluster_count"], 1)
        self.assertGreater(merged["directory_original_count"], merged["directory_merged_count"])


if __name__ == "__main__":
    unittest.main()

