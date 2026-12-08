"""Exercise the synthetic fixture contract without the third-party XSD archive."""

import json
from pathlib import Path
import unittest

from lxml import etree as E

from replay_d25a import (
    ARCHIVE_SHA256,
    CASES,
    ENTRY,
    SYNTHETIC_STABLE_KEY,
    UNCONFIRMED_LINE_KEY_CASES,
    VERSION,
    compare,
    doc,
    mutate,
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
