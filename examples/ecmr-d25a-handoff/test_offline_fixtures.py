"""Exercise the synthetic fixture contract without the third-party XSD archive."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from lxml import etree as E

from replay_d25a import (
    ARCHIVE_SHA256,
    CASES,
    ENTRY,
    SYNTHETIC_STABLE_KEY,
    UNCONFIRMED_LINE_KEY_CASES,
    VERSION,
    R,
    compare,
    compare_document_ids,
    cons,
    doc,
    mutate,
    path,
    rows,
)

ROOT = Path(__file__).resolve().parent
FIXTURES = ROOT / "fixtures"


class OfflineFixtureTests(unittest.TestCase):
    def test_committed_synthetic_fixtures_reproduce(self):
        self.assertEqual(
            {f"{name}/{side}.xml" for name, _, _ in CASES for side in ("sender", "receiver")},
            {p.relative_to(FIXTURES).as_posix() for p in FIXTURES.glob("*/*.xml")},
        )
        for number, (name, _, _) in enumerate(CASES, start=1):
            with self.subTest(case=name):
                folder = FIXTURES / name
                self.assertEqual(
                    (folder / "sender.xml").read_bytes(),
                    E.tostring(doc(number, name), encoding="UTF-8"),
                )
                self.assertEqual(
                    (folder / "receiver.xml").read_bytes(),
                    mutate(doc(number, name), name),
                )

    def test_archived_results_and_field_comparison_agree(self):
        report = json.loads((ROOT / "results.json").read_text(encoding="utf-8"))
        self.assertEqual(
            (report["schema_version"], report["root_xsd"], report["archive_sha256"]),
            (VERSION, ENTRY, ARCHIVE_SHA256),
        )
        self.assertEqual([r["case"] for r in report["results"]], [name for name, _, _ in CASES])
        for row, (name, result, reasons) in zip(report["results"], CASES):
            with self.subTest(case=name):
                key = None if name in UNCONFIRMED_LINE_KEY_CASES else SYNTHETIC_STABLE_KEY
                self.assertEqual(row["agreed_line_key"], key)
                self.assertEqual(row["sender_schema"], "valid_for_supplied_xsd")
                self.assertEqual(row["combined_result"], result)
                self.assertEqual(row["review_fields"], reasons)
                if result == "reject":
                    # XSD statuses are pinned historical outcomes here, not
                    # recomputed. The full replay needs the exact XSD archive.
                    self.assertEqual(
                        row["receiver_schema"],
                        "malformed" if name == "malformed" else "invalid_for_supplied_xsd",
                    )
                    continue
                self.assertEqual(row["receiver_schema"], "valid_for_supplied_xsd")
                folder = FIXTURES / name
                self.assertEqual(
                    compare(folder / "sender.xml", folder / "receiver.xml", agreed_line_key=key),
                    reasons,
                )
                if name in UNCONFIRMED_LINE_KEY_CASES:
                    self.assertEqual(
                        compare(
                            folder / "sender.xml",
                            folder / "receiver.xml",
                            agreed_line_key=SYNTHETIC_STABLE_KEY,
                        ),
                        [],
                    )

    def test_document_id_needs_independent_agreed_profile(self):
        folder = FIXTURES / "unchanged"
        sender, receiver = folder / "sender.xml", folder / "receiver.xml"
        agreed = "DEMO-001"
        self.assertEqual(compare_document_ids(sender, receiver,
                                              agreed_document_id=agreed), [])
        self.assertEqual(compare_document_ids(sender, receiver),
                         ["document.identity_unconfirmed"])
        self.assertEqual(compare_document_ids(sender, receiver,
                                              agreed_document_id="DEMO-OTHER"),
                         ["document.sender.identity_mismatch", "document.receiver.identity_mismatch"])
        # Derived fictional receiver snapshots; not rerun against pinned XSDs.
        # The existing comparator deliberately omits header identity.
        for mutation, finding in (("different", "document.receiver.identity_mismatch"),
                                  ("missing", "document.receiver.identity_invalid"),
                                  ("duplicate", "document.receiver.identity_invalid")):
            with self.subTest(mutation=mutation), tempfile.TemporaryDirectory() as temp:
                root = E.parse(str(receiver)).getroot()
                header = root.find(f"{{{R}}}ExchangedDocument")
                id_node = header.find(path("ID"))
                if mutation == "different":
                    id_node.text = "DEMO-DIFFERENT"
                elif mutation == "missing":
                    header.remove(id_node)
                else:
                    import copy
                    header.append(copy.deepcopy(id_node))
                sample = Path(temp) / "receiver.xml"
                sample.write_bytes(E.tostring(root))
                self.assertEqual(compare(sender, sample, agreed_line_key=SYNTHETIC_STABLE_KEY), [])
                self.assertEqual(compare_document_ids(sender, sample,
                                                      agreed_document_id=agreed), [finding])

    def test_acceptance_checklist_stages_are_not_interchangeable(self):
        # These are archived XSD results, not new schema validations. A field
        # comparison replays an existing segment; there is no authority receipt.
        archived = {
            row["case"]: row
            for row in json.loads((ROOT / "results.json").read_text(encoding="utf-8"))["results"]
        }
        for name, key, findings in (
            ("unchanged", SYNTHETIC_STABLE_KEY, []),
            ("missing_carrier", SYNTHETIC_STABLE_KEY, ["carrier.missing"]),
            ("line_lost", SYNTHETIC_STABLE_KEY, ["goods.set"]),
            ("equal_mass_unchanged_no_key", None, ["goods.line_identity_unconfirmed"]),
        ):
            with self.subTest(case=name):
                record = archived[name]
                self.assertEqual(record["sender_schema"], "valid_for_supplied_xsd")
                self.assertEqual(record["receiver_schema"], "valid_for_supplied_xsd")
                folder = FIXTURES / name
                self.assertEqual(compare(folder / "sender.xml", folder / "receiver.xml",
                                         agreed_line_key=key), findings)
        # Manually verify the checklist's worked control values from each
        # actual fixture independently. The comparator does not check header ID.
        for side in ("sender", "receiver"):
            root = E.parse(str(FIXTURES / "unchanged" / f"{side}.xml")).getroot()
            c = cons(root)
            self.assertEqual(root.findtext(f"{{{R}}}ExchangedDocument/" + path("ID")),
                             "DEMO-001")
            self.assertEqual(c.findtext(path("ID")), "DEMO-CONS-001")
            self.assertEqual([c.findtext(path(role + "/ID")) for role in
                              ("ConsignorTradeParty", "ConsigneeTradeParty", "CarrierTradeParty")],
                             ["DEMO-SENDER-001", "DEMO-RECEIVER-001", "DEMO-CARRIER-001"])
            self.assertEqual([c.findtext(path(place + "/CountryID")) for place in
                              ("CarrierAcceptanceLogisticsLocation", "ConsigneeReceiptLogisticsLocation")],
                             ["KZ", "UZ"])
            self.assertEqual([
                (row.findtext(path("SequenceNumeric")),
                 row.findtext(path("GrossWeightMeasure")),
                 row.find(path("GrossWeightMeasure")).get("unitCode"),
                 row.findtext(path("TransportLogisticsPackage/ItemQuantity")))
                for row in rows(c)
            ], [("1", "1001", "KGM", "11"), ("2", "501", "KGM", "21")])

        # No receipt/authority/transport signal is consumed by compare; prove
        # the independent onward-candidate CLI likewise returns a scoped match,
        # not an eFTI schema result. The two fixture sets describe different IDs.
        groupage = ROOT.parent / "efti-consolidation-replay"
        for name, code, status in (("clean.json", 0, "match_in_scope"),
                                   ("wrong-link.json", 1, "review")):
            with self.subTest(candidate=name):
                run = subprocess.run(
                    [sys.executable, str(groupage / "reconcile.py"),
                     str(groupage / "fixtures" / name)],
                    capture_output=True, text=True, check=False,
                )
                self.assertEqual(run.returncode, code, run.stderr)
                report = json.loads(run.stdout)
                self.assertEqual(report["scope"], "synthetic_normalized_groupage_only")
                self.assertEqual(report["status"], status)
                self.assertFalse(report["efti_schema_validation_performed"])
                self.assertNotIn("authority_receipt", report)
                if code:
                    self.assertEqual(
                        [(f["code"], f["transition"]) for f in report["findings"]],
                        [("source_consignment.changed", "consolidated_ecmr->efti_candidate")],
                    )
                else:
                    self.assertEqual(report["findings"], [])
