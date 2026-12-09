import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from scripts.validate_reviewed_memo import MEMO, RECEIPT, ROOT, validate


class ReviewedMemoTests(unittest.TestCase):
    def setUp(self):
        self.source = MEMO.read_text(encoding="utf-8")
        self.receipt = json.loads(RECEIPT.read_text(encoding="utf-8"))

    def test_reviewed_text_and_unrelated_prose_can_pass(self):
        validate(self.source, self.receipt)
        changed = self.source.replace("moderate in the relevance", "moderate about the relevance", 1)
        self.assertNotEqual(changed, self.source)
        validate(changed, self.receipt)

    def test_real_archived_failure_is_held_by_release_cli(self):
        # Original memorandum at 4af6503, line 44 (decision-sensitive subclaim).
        old = "a multi-year EBRD-backed investment program totaling €18.5 bn over 2022–2027 [U3]."
        passage = self.receipt["spans"]["risk-mechanism"]["reviewed_text"]
        changed = self.source.replace(passage.splitlines()[0], f"3. The projection depends on {old}", 1)
        self.assertNotEqual(self.source, changed)
        with TemporaryDirectory() as tmp:
            memo = Path(tmp) / "candidate.md"
            memo.write_text(changed, encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(ROOT / "scripts/validate_reviewed_memo.py"), "--memo", str(memo)],
                capture_output=True, text=True, cwd=ROOT,
            )
        self.assertEqual(result.returncode, 1)
        self.assertIn("risk-mechanism: reviewed claim changed", result.stdout)

    def test_missing_or_duplicated_marker_holds(self):
        marker = "<!-- reviewed:ebrd-185:source-summary:start -->"
        for replacement in ("", f"{marker}{marker}"):
            with self.subTest(replacement=replacement):
                with self.assertRaisesRegex(ValueError, "missing, duplicated or unregistered"):
                    validate(self.source.replace(marker, replacement, 1), self.receipt)

    def test_removed_pair_and_receipt_entry_still_holds(self):
        text = self.source
        for kind in ("start", "end"):
            text = text.replace(f"<!-- reviewed:ebrd-185:source-summary:{kind} -->", "", 1)
        self.receipt["spans"].pop("source-summary")
        with self.assertRaisesRegex(ValueError, "missing, duplicated or unregistered"):
            validate(text, self.receipt)

    def test_relocated_passage_holds(self):
        with self.assertRaisesRegex(ValueError, "source-summary: reviewed claim changed"):
            validate(self.source.replace("## Original user-supplied packet", "## A different section", 1), self.receipt)

    def test_receipt_requires_the_source_and_correct_classification(self):
        for update in (
            {"classification": "committed_funding"},
            {"source": {**self.receipt["source"], "excerpt": ""}},
        ):
            with self.subTest(update=update):
                with self.assertRaises(ValueError):
                    validate(self.source, {**self.receipt, **update})


    def test_new_unreviewed_claim_is_held_even_when_protected_lines_stay_intact(self):
        changed = self.source.replace("## Bottom line\n", "## Bottom line\n\n"
                             'The announced EUR 18.5 billion has already been committed, so increase the volume commitment now.' "\n", 1)
        self.assertNotEqual(changed, self.source)
        with self.assertRaisesRegex(ValueError, "Bottom line: decision section"):
            validate(changed, self.receipt)

    def test_decision_section_cannot_be_split_by_another_top_level_heading(self):
        changed = self.source.replace("## Bottom line\n", "## Bottom line\n\n## New subsection\n", 1)
        self.assertNotEqual(changed, self.source)
        with self.assertRaisesRegex(ValueError, "Bottom line: decision section"):
            validate(changed, self.receipt)
