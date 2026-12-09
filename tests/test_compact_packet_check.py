from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import unittest

from scripts.check_compact_packet import check_response, decide_document


class CompactPacketCheckTests(unittest.TestCase):
    def setUp(self):
        self.packet = {
            "evidence_mode": "illustrative source packet",
            "sources": [
                {"source_id": "src-shift-a", "text": "The Monday allocation is 18 wagons.",
                 "title": "terminal allocation notice", "scope": "Monday eastbound"},
                {"source_id": "src-shift-b", "text": "The Monday allocation is 22 wagons.",
                 "title": "alternate notice", "scope": "Monday eastbound"},
            ],
            "conflicts": [["src-shift-a", "src-shift-b"]],
        }
        self.answer = {
            "status": "CONFLICT",
            "evidence_mode": "illustrative source packet",
            "mechanism": "src-shift-a and src-shift-b specify different allowances for the same shift.",
            "citations": [{"source_id": source["source_id"], "quote": source["text"]}
                          for source in self.packet["sources"]],
            "requested_record": {"record_type": "signed governing allocation",
                                 "required_fields": ["permitted wagon count", "effective time"],
                                 "period_or_scope": "Monday eastbound"},
        }

    def codes(self):
        checked = check_response(self.packet, self.answer)
        self.assertEqual(checked["release"], "REVIEW")
        self.assertIsNone(checked["answer"])
        return {issue["code"] for issue in checked["issues"]}

    def test_passes_verbatim_evidence_and_a_distinct_request(self):
        self.assertEqual(check_response(self.packet, self.answer)["answer"], self.answer)

    def test_non_verbatim_quote_holds_the_answer(self):
        self.answer["citations"][0]["quote"] = "The Monday allocation is 20 wagons."
        self.assertIn("citation", self.codes())

    def test_does_not_release_an_undeclared_source_id_in_prose(self):
        self.answer["mechanism"] += " See src-invented."
        self.assertIn("mechanism_reference", self.codes())

    def test_requires_both_sides_and_a_conflict_status(self):
        self.answer["citations"].pop()
        self.assertIn("conflict", self.codes())
        self.answer["citations"].append({"source_id": "src-shift-b", "quote": "22 wagons"})
        self.answer["status"] = "SUPPORTED"
        self.assertIn("conflict", self.codes())

    def test_rejects_a_source_id_in_the_requested_record(self):
        with self.subTest("attached"):
            self.answer["requested_record"]["record_type"] = "src-shift-a"
            self.assertIn("request_reference", self.codes())
        with self.subTest("invented"):
            self.answer["requested_record"]["record_type"] = "src-invented"
            self.assertIn("request_reference", self.codes())

    def test_same_document_scope_is_held_but_later_version_is_possible(self):
        self.answer["requested_record"]["record_type"] = "Terminal allocation notice"
        self.assertIn("existing_record", self.codes())
        self.answer["requested_record"]["period_or_scope"] = "Tuesday eastbound"
        self.assertEqual(check_response(self.packet, self.answer)["release"], "PASS")

    def test_validates_input_and_requires_a_structured_request(self):
        blank = deepcopy(self.packet)
        blank["conflicts"][0][1] = "src-missing"
        self.assertEqual(check_response(blank, self.answer)["issues"][0]["code"], "packet")
        self.answer["requested_record"] = None
        self.assertIn("request", self.codes())

    def test_command_does_not_return_the_held_mechanism(self):
        self.answer["mechanism"] = "This evidence is unavailable: src-invented."
        executable = Path(__file__).resolve().parents[1] / "scripts/check_compact_packet.py"
        checked = subprocess.run([sys.executable, str(executable)], check=True, capture_output=True, text=True,
                                 input=json.dumps({"packet": self.packet, "candidate": self.answer}))
        self.assertEqual(json.loads(checked.stdout)["release"], "REVIEW")
        self.assertNotIn("src-invented", checked.stdout)


class TypedDocumentChecksTests(unittest.TestCase):
    def setUp(self):
        self.packet = {"evidence_mode": "illustrative source packet", "sources": [
            {"source_id": "src-first", "text": "First fictional document."},
            {"source_id": "src-second", "text": "Second fictional document."},
        ]}
        self.answer = {"status": "SUPPORTED", "mechanism": "Fictional claim.",
                       "evidence_mode": self.packet["evidence_mode"], "citations": [
                           {"source_id": source["source_id"], "quote": source["text"]}
                           for source in self.packet["sources"]],
                       "requested_record": None}

    def status_check(self):
        row = {"source_id": "src-first", "entity": "warehouse A", "status": "completed",
               "status_on": "2026-07-10", "available_on": "2026-07-12"}
        check = {"kind": "status_at_date", "entity": "warehouse A", "required_status": "completed",
                 "decision_date": "2026-07-12", "rows": [row]}
        self.packet["document_check"] = check
        return check, row

    def compare(self):
        row = {"source_id": "src-first", "measure": "released wagons", "unit": "wagons",
               "scope": "outbound berth A", "period": "2026 Q2"}
        other = {**row, "source_id": "src-second"}
        self.packet["document_check"] = {"kind": "comparison", "rows": [row, other]}
        return other

    def assert_review(self, code):
        result = check_response(self.packet, self.answer)
        self.assertEqual(result["release"], "REVIEW")
        self.assertIsNone(result["answer"])
        self.assertIn(code, {issue["code"] for issue in result["issues"]})

    def test_effect_and_availability_on_the_decision_day_are_in_scope(self):
        _, row = self.status_check()
        row["status_on"] = "2026-07-12"
        self.assertEqual(check_response(self.packet, self.answer)["release"], "PASS")

    def test_submitted_is_not_completed(self):
        _, row = self.status_check()
        row["status"] = "submitted"
        self.assert_review("document_status")

    def test_future_effect_and_late_availability_each_hold(self):
        for field in ("status_on", "available_on"):
            with self.subTest(field=field):
                _, row = self.status_check()
                row[field] = "2026-07-13"
                self.assert_review("document_date")

    def test_latest_status_cannot_be_overridden_by_citing_an_old_record(self):
        check, row = self.status_check()
        check["rows"].append({**row, "source_id": "src-second", "status": "revoked",
                              "status_on": "2026-07-11"})
        self.answer["citations"].pop()
        self.assert_review("document_status")

    def test_latest_support_requires_a_citation(self):
        self.status_check()
        self.answer["citations"].pop(0)
        self.assert_review("document_source")

    def test_missing_date_requires_evidence_but_allows_a_missing_record_answer(self):
        _, row = self.status_check()
        row.pop("available_on")
        self.assert_review("document_date")
        self.answer.update(status="NEEDS_RECORD", requested_record={
            "record_type": "dated status notice", "required_fields": ["date of availability"],
            "period_or_scope": "by 12 July for warehouse A",
        })
        self.assertEqual(check_response(self.packet, self.answer)["release"], "PASS")

    def test_matching_measure_dimensions_require_both_citations(self):
        row = self.compare()
        row["unit"] = " WAGONS "
        self.assertEqual(check_response(self.packet, self.answer)["release"], "PASS")
        self.answer["citations"].pop()
        self.assert_review("document_source")

    def test_each_incompatible_dimension_holds(self):
        for field in ("measure", "unit", "scope", "period"):
            with self.subTest(field=field):
                row = self.compare()
                row[field] = "different"
                self.assert_review("document_comparison")

    def comparison_target(self):
        row = self.compare()
        target = {key: value for key, value in row.items() if key != "source_id"}
        self.packet["document_check"]["target"] = target
        return target

    def test_exact_target_is_echoed_and_releases_with_both_citations(self):
        target = self.comparison_target()
        target["scope"] = "  OUTBOUND  BERTH A "
        decision = decide_document(self.packet)
        self.assertEqual(decision["status"], "SUPPORTED")
        self.assertEqual(decision["check"]["target"], target)
        self.assertEqual(check_response(self.packet, self.answer)["release"], "PASS")

    def test_matching_pair_cannot_support_a_different_target(self):
        target = self.comparison_target()
        target.update(scope="outbound berth B", period="2026 Q3")
        executable = Path(__file__).resolve().parents[1] / "scripts/check_compact_packet.py"
        checked = subprocess.run([sys.executable, str(executable), "--decide"], check=True, capture_output=True,
                                 text=True, input=json.dumps(self.packet))
        result = json.loads(checked.stdout)
        self.assertEqual(result["status"], "NEEDS_RECORD")
        self.assertEqual(result["reason"], "document_comparison")
        self.assertEqual(result["different_fields"], ["scope", "period"])
        self.assert_review("document_comparison")

    def test_rejects_malformed_targets_without_falling_back_to_pair_only(self):
        valid = self.comparison_target()
        invalid = (None, [], {**valid, "scpoe": "outbound berth A"}, {**valid, "scope": "  "},
                   {**valid, "period": 2026}, {k: v for k, v in valid.items() if k != "unit"})
        for target in invalid:
            with self.subTest(target=target):
                self.packet["document_check"]["target"] = target
                self.assertEqual(decide_document(self.packet)["reason"], "packet")
                self.assert_review("packet")

    def test_unregistered_metadata_row_holds(self):
        _, row = self.status_check()
        row["source_id"] = "src-unknown"
        self.assert_review("packet")

    def test_decides_from_latest_eligible_record_without_a_candidate(self):
        check, row = self.status_check()
        check["rows"].append({**row, "source_id": "src-second", "status": "revoked",
                              "status_on": "2026-07-11", "available_on": "2026-07-13"})
        decision = decide_document(self.packet)
        self.assertEqual(decision["status"], "SUPPORTED")
        self.assertEqual(decision["source_ids"], ["src-first"])
        self.assertEqual(decision["records"][0]["status"], "completed")
        self.assertEqual(decision["check"]["decision_date"], "2026-07-12")

    def test_explains_a_positive_claim_outside_the_cutoff(self):
        _, row = self.status_check()
        row["available_on"] = "2026-07-13"
        result = decide_document(self.packet)
        self.assertEqual((result["status"], result["reason"]), ("NEEDS_RECORD", "document_date"))
        self.assertEqual(result["records"][0]["available_on"], "2026-07-13")
        self.assertIn("available by the decision date", result["verification_request"])

    def test_reports_same_day_conflict_and_keeps_legacy_release_code(self):
        check, row = self.status_check()
        check["rows"].append({**row, "source_id": "src-second", "status": "pending"})
        decision = decide_document(self.packet)
        self.assertEqual(decision["status"], "CONFLICT")
        self.assertEqual(decision["source_ids"], ["src-first", "src-second"])
        self.assertEqual(decision["conflicts"], [["src-first", "src-second"]])
        self.assert_review("document_status")

    def test_declared_conflicts_take_precedence_without_a_candidate(self):
        self.status_check()
        self.packet["conflicts"] = [["src-first", "src-second"]]
        decision = decide_document(self.packet)
        self.assertEqual((decision["status"], decision["reason"]), ("CONFLICT", "conflict"))
        self.assertEqual(decision["source_ids"], ["src-first", "src-second"])

    def test_comparison_identifies_differing_fields(self):
        row = self.compare()
        row.update(unit="tonnes", scope="all berths")
        result = decide_document(self.packet)
        self.assertEqual(result["status"], "NEEDS_RECORD")
        self.assertEqual(result["different_fields"], ["unit", "scope"])
        self.assertEqual(result["source_ids"], ["src-first", "src-second"])

    def test_optional_metadata_and_new_cli_entry_point(self):
        self.assertEqual(decide_document(self.packet)["reason"], "document_check_missing")
        self.assertEqual(check_response(self.packet, self.answer)["release"], "PASS")
        self.compare()
        executable = Path(__file__).resolve().parents[1] / "scripts/check_compact_packet.py"
        checked = subprocess.run([sys.executable, str(executable), "--decide"], check=True,
                                 capture_output=True, text=True, input=json.dumps(self.packet))
        self.assertEqual(json.loads(checked.stdout)["status"], "SUPPORTED")
