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

    def test_duplicate_has_no_guessed_resolution(self):
        p = self.e["receiver"]["packages"]
        p.append(deepcopy(p[0]))
        self.assertEqual(self.codes(), ["package.duplicate"])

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

    def test_cli_outputs_status_and_exit_code(self):
        with TemporaryDirectory() as tmp:
            links = Path(tmp) / "links.json"
            for dropped in (False, True):
                if dropped:
                    self.e["receiver"]["packages"].pop()
                links.write_text(json.dumps(self.e), encoding="utf-8")
                r = subprocess.run([sys.executable, str(HERE / "package_handoff.py"),
                                    str(SENDER), str(RECEIVER), str(links),
                                    "--confirmed-profile", PROFILE],
                                   text=True, capture_output=True, check=False)
                self.assertEqual(r.returncode, int(dropped), r.stderr)
                self.assertEqual(json.loads(r.stdout)["status"],
                                 "review" if dropped else "match_in_scope")
