#!/usr/bin/env python3
"""Fail closed when reviewed passages of the Middle Corridor memo drift."""
from __future__ import annotations

import argparse
from datetime import date
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
MEMO = ROOT / "examples/user-provided-sources-middle-corridor.md"
RECEIPT = ROOT / "examples/reviewed-middle-corridor-claims.json"
MARKER = re.compile(r"<!-- reviewed:ebrd-185:([a-z-]+):(start|end) -->")
SECTION = re.compile(r"^## (.+)$", re.M)
SPANS = {"source-summary", "risk-mechanism", "primary-source-note"}


def validate(text: str, review: dict) -> None:
    if (review["memo"] != MEMO.relative_to(ROOT).as_posix()
            or review["claim_id"] != "ebrd-185"
            or review["classification"] != "estimated_infrastructure_needs"):
        raise ValueError("invalid EBRD needs review receipt")
    date.fromisoformat(review["reviewed_on"])
    source = review["source"]
    if (not source["url"].startswith("https://www.ebrd.com/")
            or not source["locator"].strip() or not source["excerpt"].strip()):
        raise ValueError("review receipt must include an EBRD source, locator and exact excerpt")
    spans = review["spans"]
    markers = list(MARKER.finditer(text))
    if set(spans) != SPANS or sorted(m.groups() for m in markers) != sorted(
        (name, boundary) for name in SPANS for boundary in ("start", "end")
    ):
        raise ValueError("reviewed memo passages are missing, duplicated or unregistered")
    for first, last in zip(markers[::2], markers[1::2]):
        name = first[1]
        if first[2] != "start" or last.groups() != (name, "end"):
            raise ValueError("reviewed memo markers are misordered or nested")
        headers = SECTION.findall(text[:first.start()])
        span = spans[name]
        line_start = text.rfind("\n", 0, first.start()) + 1
        line_end = text.find("\n", last.end())
        line_end = len(text) if line_end == -1 else line_end
        observed = (text[line_start:first.start()] + text[first.end():last.start()]
                    + text[last.end():line_end])
        if (not headers or headers[-1] != span["section"]
                or observed != span["reviewed_text"]):
            raise ValueError(f"{name}: reviewed claim changed; renew source review before release")
        if any(line.startswith("## ") for line in span["reviewed_text"].splitlines()):
            raise ValueError(f"{name}: a reviewed span must stay within one section")
    if source["url"] not in spans["primary-source-note"]["reviewed_text"]:
        raise ValueError("reviewed primary-source note does not link the receipt's source")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--memo", type=Path, default=MEMO, help="verify a candidate against the tracked receipt")
    args = parser.parse_args()
    try:
        validate(args.memo.read_text(encoding="utf-8"), json.loads(RECEIPT.read_text(encoding="utf-8")))
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        print(f"ERROR: {exc}")
        return 1
    print("ok: EBRD needs passages match the reviewed receipt; this is not source verification")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
