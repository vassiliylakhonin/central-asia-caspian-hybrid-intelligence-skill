from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import unittest

from scripts.check_compact_packet import check_response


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
