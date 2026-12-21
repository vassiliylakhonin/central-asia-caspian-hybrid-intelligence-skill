"""Regressions on fictional scan links attached to the existing eCMR replay pair."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from package_handoff import PROFILE, SCHEMA, check, unique_object
from replay_d25a import SYNTHETIC_STABLE_KEY, compare

HERE = Path(__file__).resolve().parent
PAIR = HERE / "fixtures" / "equal_mass_unchanged_no_key"
SENDER, RECEIVER = PAIR / "sender.xml", PAIR / "receiver.xml"


def evidence():
    # These are fictional IDs: no label format or physical scan stream was supplied.
    return {
        side: {"xml_sha256": sha256(xml.read_bytes()).hexdigest(), "packages": [
            {"package_id": f"DEMO-PKG-{row}-{i:02}", "line_id": f"DEMO-ROW-{row}"}
            for row in (1, 2) for i in range(1, 13)
        ]}
        for side, xml in (("sender", SENDER), ("receiver", RECEIVER))
    }


class PackageHandoffTests(unittest.TestCase):
    def setUp(self):
        self.e = evidence()
        self.xml = SENDER.read_bytes(), RECEIVER.read_bytes()

    def verify(self, profile=PROFILE):
        return check(*self.xml, self.e, confirmed_profile=profile)

    def codes(self, profile=PROFILE):
        return [issue["code"] for issue in self.verify(profile)["findings"]]

    def test_reordered_scan_list_is_harmless(self):
        self.e["receiver"]["packages"].reverse()
        self.assertEqual(self.verify()["status"], "match_in_scope")

    def test_equal_counts_and_weight_hide_swapped_associations(self):
        # The incumbent XML-only line comparison passes on the same pair when
        # given its agreed synthetic ordinal key. That comparison does not see
        # the added package-link evidence. Without that key, it already reviews.
        self.assertEqual(compare(SENDER, RECEIVER, agreed_line_key=SYNTHETIC_STABLE_KEY), [])
        self.assertEqual(compare(SENDER, RECEIVER), ["goods.line_identity_unconfirmed"])
        p = self.e["receiver"]["packages"]
        p[0]["line_id"], p[12]["line_id"] = p[12]["line_id"], p[0]["line_id"]
        r = self.verify()
        self.assertEqual(r["schema"], SCHEMA)
        self.assertEqual(r["status"], "review")
        self.assertEqual(r["findings"], [
            {"code": "package.line_reassigned", "package_id": "DEMO-PKG-1-01",
             "sender_line_id": "DEMO-ROW-1", "receiver_line_id": "DEMO-ROW-2"},
            {"code": "package.line_reassigned", "package_id": "DEMO-PKG-2-01",
             "sender_line_id": "DEMO-ROW-2", "receiver_line_id": "DEMO-ROW-1"},
        ])
        self.assertFalse(r["physical_custody_verified"])

    def test_one_missing_scan(self):
        self.e["receiver"]["packages"].pop()
        self.assertEqual(self.codes(), ["line.package_count_mismatch", "package.missing"])

    def test_incomplete_links_do_not_create_a_count_mismatch(self):
        for side in ("sender", "receiver"):
            with self.subTest(side=side):
                self.e = evidence()
                self.e[side]["packages"][0].pop("line_id")
                self.assertEqual(self.verify()["findings"], [
                    {"code": "evidence.package_invalid", "side": side},
                ])

    def test_duplicate_has_no_guessed_resolution(self):
        p = self.e["receiver"]["packages"]
        p.append(deepcopy(p[0]))
        self.assertEqual(self.codes(), ["package.duplicate"])

    def test_invalid_row_cannot_hide_an_independent_excess(self):
        packages = self.e["receiver"]["packages"]
        packages[0].pop("line_id")
        packages.append({"package_id": "DEMO-EXTRA", "line_id": "DEMO-ROW-2"})
        self.assertEqual(self.verify()["findings"], [
            {"code": "evidence.package_invalid", "side": "receiver"},
            {"code": "line.package_count_mismatch", "side": "receiver",
             "line_id": "DEMO-ROW-2", "declared": 12, "linked": 13},
        ])

    def test_conflicting_duplicate_is_not_assigned_by_input_order(self):
        packages = self.e["receiver"]["packages"]
        packages.append({**packages[0], "line_id": "DEMO-ROW-2"})
        self.assertEqual(self.codes(), ["package.duplicate"])
        packages.reverse()
        self.assertEqual(self.codes(), ["package.duplicate"])

    def test_one_unknown_row_cannot_explain_two_missing_links(self):
        packages = self.e["receiver"]["packages"]
        packages.pop()
        packages[-1].pop("line_id")
        self.assertEqual(self.codes(), ["evidence.package_invalid", "line.package_count_mismatch"])

    def test_no_usable_rows_cannot_establish_counts(self):
        self.e["receiver"]["packages"] = [{"package_id": "DEMO-UNASSIGNED"}]
        self.assertEqual(self.codes(), ["evidence.package_invalid"])

    def test_replacement_same_count(self):
        self.e["receiver"]["packages"][0]["package_id"] = "DEMO-ADDED"
        self.assertEqual(self.codes(), ["package.extra", "package.missing"])

    def test_unknown_key_two_distinct_findings(self):
        self.e["receiver"]["packages"][0]["line_id"] = "GUESS"
        self.assertEqual(self.codes(), ["line.package_count_mismatch", "line.unknown",
                                        "package.line_reassigned"])

    def test_binding_mismatch_does_not_compare_associations(self):
        self.e["receiver"]["xml_sha256"] = "0" * 64
        self.assertEqual(self.codes(), ["evidence.xml_binding_mismatch"])

    def test_no_profile_no_guessed_key(self):
        self.assertEqual(self.codes(None), ["identity.profile_unconfirmed"])

    def test_ambiguous_xml_line_key(self):
        changed = self.xml[1].replace(b"DEMO-ROW-2", b"DEMO-ROW-1")
        self.xml = self.xml[0], changed
        self.e["receiver"]["xml_sha256"] = sha256(changed).hexdigest()
        self.assertEqual(self.codes(), ["xml.profile_invalid"])

    def test_doctype_refused(self):
        self.xml = self.xml[0], b'<!DOCTYPE eCMR>' + self.xml[1]
        self.assertEqual(self.codes(), ["xml.profile_invalid"])

    def test_duplicate_json_key_refused(self):
        with self.assertRaisesRegex(ValueError, "duplicate JSON key"):
            json.loads('{"receiver": {}, "receiver": {}}', object_pairs_hook=unique_object)

    def run_cli(self, expected_exit):
        with TemporaryDirectory() as tmp:
            links = Path(tmp) / "links.json"
            links.write_text(json.dumps(self.e), encoding="utf-8")
            run = subprocess.run([sys.executable, str(HERE / "package_handoff.py"),
                                  str(SENDER), str(RECEIVER), str(links),
                                  "--confirmed-profile", PROFILE],
                                 text=True, capture_output=True, check=False)
            self.assertEqual(run.returncode, expected_exit, run.stderr)
            return json.loads(run.stdout)

    def test_cli_outputs_status_and_exit_code(self):
        self.assertEqual(self.run_cli(0)["status"], "match_in_scope")
        self.e["receiver"]["packages"].pop()
        self.assertEqual(self.run_cli(1)["status"], "review")

    def test_cli_distinguishes_missing_evidence_from_reassignment(self):
        for side in ("sender", "receiver"):
            for case in ("absent", "omitted", "empty", "null"):
                with self.subTest(side=side, case=case):
                    self.e = evidence()
                    if case == "absent":
                        del self.e[side]
                    elif case == "omitted":
                        del self.e[side]["packages"]
                    else:
                        self.e[side]["packages"] = [] if case == "empty" else None
                    report = self.run_cli(1)
                    self.assertEqual(report["status"], "review")
                    self.assertEqual(report["findings"], [
                        {"code": "evidence.packages_missing", "side": side},
                    ])

        self.e = evidence()
        links = self.e["receiver"]["packages"]
        links[0]["line_id"], links[12]["line_id"] = links[12]["line_id"], links[0]["line_id"]
        self.assertEqual([f["code"] for f in self.run_cli(1)["findings"]],
                         ["package.line_reassigned"] * 2)
