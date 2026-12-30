"""Illustrative input only. Exercise the registered trade audit."""
import json
from hashlib import sha256
import unittest
from pathlib import Path

from central_asia_caspian_compliance_server.server import audit_trade_packet


def trial():
    return json.loads((Path(__file__).parents[1] / "examples/corridor-quote-check-01/trial.json").read_text())


def complete():
    packet = trial()
    pair = packet["quote_review"]
    pair["quotes"][1].update(destination=pair["destination"], extras="400.01")
    return packet


def audit(p):
    return json.loads(audit_trade_packet(p))


class DocumentTests(unittest.TestCase):
    def test_party_evidence(self):
        for key, value, expected in [
            ("buyer", None, "needs_human_review"),
            ("seller", None, "needs_human_review"),
            ("buyer", "Другой адресат", "fail"),
            ("seller", "其他厂商", "fail"),
            ("buyer", "Пример Алматы", "pass"),
        ]:
            with self.subTest(key=key, value=value):
                p = trial()
                p.pop("quote_review")
                p["documents"][1][key] = value
                r = audit(p)
                self.assertEqual(r["aggregate"], expected)
                self.assertEqual(bool(r["flags"]), expected == "fail")
                self.assertNotIn("quote_review", r)

    def test_known_mismatch_survives_unknown_role(self):
        p = complete()
        p["documents"][1].update(seller="Different", buyer=None)
        r = audit(p)
        self.assertEqual(r["aggregate"], "fail")
        self.assertNotIn("lowest_source_ids", r["quote_review"])


class QuoteTests(unittest.TestCase):
    def test_wrong_address_and_unknown_fee(self):
        r = audit(trial())
        self.assertEqual(r["aggregate"], "needs_human_review")
        self.assertFalse(r["flags"])
        review = r["quote_review"]
        self.assertEqual(review["eligible_source_ids"], ["A"])
        self.assertEqual(set(review["issues"]["B"]), {"destination_mismatch", "extras_missing"})
        self.assertNotIn("totals", review)
        self.assertNotIn("lowest_source_ids", review)

    def test_no_ranking_on_incomplete_inputs(self):
        for key, value in [
            ("extras", None), ("base", None), ("endpoint", "terminal"),
            ("endpoint", "forwarder_warehouse"), ("destination", "Other warehouse"),
            ("destination", None), ("currency", "CNY"), ("origin", "Different pickup"),
            ("shipment", "Other load"), ("valid_until", "2027-01-09"),
            ("valid_from", "2027-01-11"), ("valid_until", None),
        ]:
            with self.subTest(key=key):
                p = complete()
                p["quote_review"]["quotes"][1][key] = value
                r = audit(p)
                self.assertEqual(r["aggregate"], "needs_human_review")
                self.assertNotIn("lowest_source_ids", r["quote_review"])
                self.assertFalse(r["flags"])

    def test_money_and_ties(self):
        for extras, lowest in [("400.01", ["A"]), ("400", ["A", "B"]), ("0", ["B"])]:
            with self.subTest(extras=extras):
                p = complete()
                p["quote_review"]["quotes"][1]["extras"] = extras
                p["quote_review"]["quotes"].reverse()
                r = audit(p)
                self.assertEqual(r["aggregate"], "pass")
                self.assertEqual(r["quote_review"]["lowest_source_ids"], lowest)
                self.assertTrue(r["human_review_required"])

    def test_no_ranking_on_document_gap(self):
        p = complete()
        p["documents"][1].pop("currency")
        r = audit(p)
        self.assertEqual(r["aggregate"], "needs_human_review")
        self.assertNotIn("lowest_source_ids", r["quote_review"])

    def test_invalid_input(self):
        for key, value in [("source_id", "A"), ("base", True), ("base", "NaN"), ("extras", "-1")]:
            with self.subTest(key=key):
                p = complete()
                p["quote_review"]["quotes"][1][key] = value
                self.assertEqual(audit(p)["status"], "invalid_input")

    def test_missing_offer_and_missing_payer_require_review(self):
        for missing in ("quote", "insurance_paid_by", "freight_paid_by"):
            with self.subTest(missing=missing):
                p = complete()
                if missing == "quote":
                    p["quote_review"]["quotes"].pop()
                else:
                    p.pop(missing)
                result = audit(p)
                self.assertEqual(result["aggregate"], "needs_human_review")
                self.assertNotIn("totals", result["quote_review"])
                self.assertFalse(result["flags"])

    def test_totals_remain_exact_at_the_input_limit(self):
        p = complete()
        a, b = p["quote_review"]["quotes"]
        a.update(base="999999999999999999.999999", extras="0.000001")
        b.update(base="999999999999999999.999999", extras="0.000002")
        result = audit(p)["quote_review"]
        self.assertEqual(result["lowest_source_ids"], ["A"])
        self.assertEqual(result["totals"]["A"], "1000000000000000000.000000")

    def test_bilingual_eu_decision_card_through_registered_tool(self):
        import anyio

        from central_asia_caspian_compliance_server.server import mcp

        path = Path(__file__).parents[1] / "examples/eu-shipment-decision-card/decision-card.json"
        card = json.loads(path.read_text())
        self.assertTrue(card["synthetic"])
        packet = card["packet"]
        reply = anyio.run(mcp.call_tool, "audit_trade_packet", {"packet": packet})
        self.assertFalse(reply.is_error)
        review = json.loads(reply.content[0].text)["quote_review"]
        self.assertEqual(review["status"], "comparable")
        self.assertEqual(review["totals"], {"A": "3550", "B": "3400"})
        self.assertEqual(review["lowest_source_ids"], ["B"])

        packet["quote_review"]["quotes"][0].update(card["unconfirmed_a"])
        reply = anyio.run(mcp.call_tool, "audit_trade_packet", {"packet": packet})
        self.assertFalse(reply.is_error)
        review = json.loads(reply.content[0].text)["quote_review"]
        self.assertEqual(review["status"], "needs_human_review")
        self.assertEqual(
            set(review["issues"]["A"]),
            {"destination_mismatch", "final_delivery_unconfirmed", "extras_missing"},
        )
        self.assertNotIn("totals", review)
        self.assertNotIn("lowest_source_ids", review)

    def test_registered_tool_withholds_the_ranking(self):
        import anyio

        from central_asia_caspian_compliance_server.server import mcp

        reply = anyio.run(mcp.call_tool, "audit_trade_packet", {"packet": trial()})
        self.assertFalse(reply.is_error)
        result = json.loads(reply.content[0].text)
        self.assertEqual(result, audit(trial()))
        self.assertNotIn("lowest_source_ids", result["quote_review"])


class ChargeCoverageTests(unittest.TestCase):
    @staticmethod
    def example():
        path = Path(__file__).parents[1] / "examples/corridor-quote-check-01/charge-coverage.synthetic.json"
        return json.loads(path.read_text())

    def test_zero_extras_do_not_cover_unpriced_fee(self):
        review = audit(self.example())["quote_review"]
        self.assertEqual(review["issues"]["A"], ["charge_storage_waiting_unpriced"])
        self.assertEqual(review["eligible_source_ids"], ["B"])
        self.assertEqual(review["status"], "needs_human_review")
        self.assertNotIn("totals", review)
        self.assertNotIn("lowest_source_ids", review)
        self.assertEqual(review["charge_scope"]["basis"], "caller_asserted_not_verified")
        self.assertEqual(review["charge_scope"]["not_assessed_items"], ["brokerage", "duty", "taxes"])

    @staticmethod
    def confirmed():
        packet = ChargeCoverageTests.example()
        a = packet["quote_review"]["quotes"][0]
        a["extras"] = "320"
        a["charge_coverage"]["storage_waiting"] = {
            "status": "included_in_extras", "evidence_ref": "Synthetic revised offer A, line 3",
        }
        return packet

    def test_confirmed_scope_reverses_headline_choice_via_registered_mcp(self):
        import anyio
        from central_asia_caspian_compliance_server.server import mcp

        p = self.confirmed()
        reply = anyio.run(mcp.call_tool, "audit_trade_packet", {"packet": p})
        self.assertFalse(reply.is_error)
        r = json.loads(reply.content[0].text)
        review = r["quote_review"]
        self.assertEqual(review["status"], "comparable")
        self.assertEqual(review["totals"], {"A": "2170", "B": "2050"})
        self.assertEqual(review["lowest_source_ids"], ["B"])
        self.assertIn("not an all-in price", review["charge_scope"]["detail"])
        self.assertTrue(r["human_review_required"])

    def test_missing_excluded_evidence_and_rationale_block(self):
        for claim, issue in [
            (None, "missing"),
            ({"status": "excluded"}, "excluded"),
            ({"status": "included_in_extras"}, "evidence_ref_missing"),
            ({"status": "included_in_base"}, "evidence_ref_missing"),
            ({"status": "not_applicable"}, "rationale_missing"),
            ({"status": "not_applicable", "evidence_ref": "Synthetic note"}, "rationale_missing"),
        ]:
            with self.subTest(claim=claim):
                p = self.confirmed()
                coverage = p["quote_review"]["quotes"][0]["charge_coverage"]
                if claim is None:
                    coverage.pop("storage_waiting")
                else:
                    coverage["storage_waiting"] = claim
                r = audit(p)
                review = r["quote_review"]
                self.assertEqual(r["aggregate"], "needs_human_review")
                self.assertEqual(review["issues"]["A"], ["charge_storage_waiting_" + issue])
                self.assertNotIn("totals", review)
                self.assertNotIn("lowest_source_ids", review)

    def test_not_applicable_requires_explicit_rationale(self):
        p = self.confirmed()
        a = p["quote_review"]["quotes"][0]
        a["extras"] = "0"
        a["charge_coverage"]["storage_waiting"] = {
            "status": "not_applicable", "rationale": "Synthetic fixed pickup and no waiting cost in compared scope.",
        }
        review = audit(p)["quote_review"]
        self.assertEqual(review["status"], "comparable")
        self.assertEqual(review["lowest_source_ids"], ["A"])

    def test_coverage_without_requested_scope_is_not_ignored(self):
        p = self.confirmed()
        p["quote_review"].pop("required_charge_items")
        review = audit(p)["quote_review"]
        self.assertEqual(review["status"], "needs_human_review")
        self.assertEqual(review["issues"]["A"], ["required_charge_items_missing"])
        self.assertNotIn("totals", review)

    def test_invalid_opt_in_inputs(self):
        for required in ([], ["unknown"], ["last_mile", "last_mile"]):
            with self.subTest(required=required):
                p = self.confirmed()
                p["quote_review"]["required_charge_items"] = required
                self.assertEqual(audit(p)["status"], "invalid_input")
        for claim in (
            {"status": "unknown"},
            {"status": "included_in_base", "evidence_ref": "  "},
            {"status": "not_applicable", "rationale": " "},
            {"status": "included_in_base", "verified": True},
        ):
            with self.subTest(claim=claim):
                p = self.confirmed()
                p["quote_review"]["quotes"][0]["charge_coverage"]["storage_waiting"] = claim
                self.assertEqual(audit(p)["status"], "invalid_input")

    def test_document_gate_still_blocks_complete_coverage(self):
        p = self.confirmed()
        p["documents"][1].pop("currency")
        r = audit(p)
        self.assertEqual(r["quote_review"]["eligible_source_ids"], ["A", "B"])
        self.assertEqual(r["aggregate"], "needs_human_review")
        self.assertNotIn("totals", r["quote_review"])

    def test_default_legacy_responses_are_byte_identical(self):
        expected = [
            (trial(), "b94d1127f2cc40320391e2514d7f5e03c4c86fbd33cf8f30bd95e0f13477c194"),
            (complete(), "a29971aab843543f50fafe61cb92def519ae898facc74b5a6d28a3c1cd6ff32f"),
        ]
        for packet, digest in expected:
            self.assertEqual(sha256(audit_trade_packet(packet).encode()).hexdigest(), digest)
