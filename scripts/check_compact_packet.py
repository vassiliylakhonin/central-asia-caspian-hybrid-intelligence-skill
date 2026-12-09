#!/usr/bin/env python3
"""Decide from verified document fields or check a compact answer before release."""

from __future__ import annotations

import argparse
from datetime import date
import json
import re
import sys


SOURCE_ID = re.compile(r"\bsrc-[a-z0-9][a-z0-9_-]*\b", re.IGNORECASE)
EVIDENCE_MODES = ("illustrative source packet", "user-provided sources", "reasoning-only", "live-source-backed")
STATUSES = ("SUPPORTED", "NEEDS_RECORD", "CONFLICT")
RECORD_FIELDS = {"record_type", "required_fields", "period_or_scope"}
COMPARISON_FIELDS = ("measure", "unit", "scope", "period")
STATUS_FIELDS = ("entity", "status", "status_on", "available_on")
ISSUES = {
    "packet": "Supply a valid source packet and identify both source IDs for any declared conflict.",
    "answer": "Request a complete compact response with the packet's evidence mode and a valid status.",
    "citation": "Check the source ID and copy the exact passage from that source.",
    "mechanism_reference": "Attach a valid citation to each source ID mentioned in the mechanism.",
    "conflict": "Check both sides of the unresolved conflict and request the record that could reconcile them.",
    "request": "Specify the missing record type, the fields needed, and the period or scope.",
    "request_reference": "Describe the record still needed without assigning it a source ID.",
    "existing_record": "Request a distinct record or a different period or scope from the material already supplied.",
    "document_status": "Request a record that establishes the required status for the named entity.",
    "document_date": "Request a dated record that establishes when the status applied and was available by the decision date.",
    "document_comparison": "Request a comparable pair with the same measure, unit, scope and period.",
    "document_source": "Cite the dated status record or both comparable records used for the document check.",
    "document_check_missing": "Supply verified status and dates or two comparable observations for this packet.",
}


def nonempty(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def normalized(text: str) -> str:
    return " ".join(text.casefold().split())


def packet_sources(packet: object) -> dict | None:
    if not isinstance(packet, dict) or packet.get("evidence_mode") not in EVIDENCE_MODES:
        return None
    rows = packet.get("sources")
    if not isinstance(rows, list):
        return None
    sources = {}
    for source in rows:
        if not isinstance(source, dict):
            return None
        source_id = source.get("source_id")
        if (not nonempty(source_id) or not SOURCE_ID.fullmatch(source_id) or source_id != source_id.lower()
                or source_id in sources or not nonempty(source.get("text"))):
            return None
        if ("title" in source or "scope" in source) and not (
            nonempty(source.get("title")) and nonempty(source.get("scope"))
        ):
            return None
        sources[source_id] = source
    return sources


def request_issues(request: object, sources: dict, required: bool) -> list[str]:
    if request is None and not required:
        return []
    if not isinstance(request, dict) or set(request) != RECORD_FIELDS:
        return ["request"]
    fields = request["required_fields"]
    if not (nonempty(request["record_type"]) and nonempty(request["period_or_scope"])
            and isinstance(fields, list) and fields and all(nonempty(field) for field in fields)):
        return ["request"]

    parts = [request["record_type"], request["period_or_scope"], *fields]
    issues = ["request_reference"] if any(SOURCE_ID.search(part) for part in parts) else []
    kind = normalized(request["record_type"])
    scope = normalized(request["period_or_scope"])
    if any(kind == normalized(source["text"]) or (kind, scope) ==
           (normalized(source.get("title", "")), normalized(source.get("scope", "")))
           for source in sources.values()):
        issues.append("existing_record")
    return issues


def valid_document_check(check: object, sources: dict) -> bool:
    if check is None:
        return True
    if not isinstance(check, dict) or check.get("kind") not in ("status_at_date", "comparison"):
        return False
    rows = check.get("rows")
    if not isinstance(rows, list) or not all(
        isinstance(row, dict) and nonempty(row.get("source_id")) and row["source_id"] in sources
        for row in rows
    ):
        return False
    if check["kind"] == "comparison" and "target" in check:
        target = check["target"]
        if (not isinstance(target, dict) or set(target) != set(COMPARISON_FIELDS)
                or any(not nonempty(target[field]) for field in COMPARISON_FIELDS)):
            return False
    source_ids = [row["source_id"] for row in rows]
    return len(source_ids) == len(set(source_ids))


def iso_date(value: object) -> date | None:
    if not isinstance(value, str):
        return None
    try:
        parsed = date.fromisoformat(value)
    except ValueError:
        return None
    return parsed if parsed.isoformat() == value else None


def document_result(reason=None, rows=(), *, conflicts=(), different_fields=()):
    status = "CONFLICT" if conflicts else "NEEDS_RECORD" if reason else "SUPPORTED"
    requested = ISSUES["conflict"] if conflicts else ISSUES.get(reason)
    record_fields = ("source_id", *STATUS_FIELDS, *COMPARISON_FIELDS)
    source_ids = [row["source_id"] for row in rows]
    source_ids.extend(source_id for pair in conflicts for source_id in pair)
    return {"status": status, "reason": reason, "verification_request": requested,
            "source_ids": list(dict.fromkeys(source_ids)),
            "records": [{field: row[field] for field in record_fields if nonempty(row.get(field))} for row in rows],
            "different_fields": list(different_fields), "conflicts": [list(pair) for pair in conflicts]}


def dated_status(check: dict) -> dict:
    entity, expected = check.get("entity"), check.get("required_status")
    if not nonempty(entity) or not nonempty(expected):
        return document_result("document_status")
    cutoff = iso_date(check.get("decision_date"))
    if cutoff is None:
        return document_result("document_date")
    applicable = [row for row in check["rows"] if nonempty(row.get("entity"))
                  and normalized(row["entity"]) == normalized(entity)]
    if not applicable or any(not nonempty(row.get("status")) for row in applicable):
        return document_result("document_status", applicable)

    eligible = []
    for row in applicable:
        status_on = iso_date(row.get("status_on"))
        available_on = iso_date(row.get("available_on"))
        if status_on is None or available_on is None:
            return document_result("document_date", [row])
        if max(status_on, available_on) <= cutoff:
            eligible.append((status_on, row))
    if not eligible:
        return document_result("document_date", applicable)
    latest_date = max(day for day, _ in eligible)
    latest = [row for day, row in eligible if day == latest_date]
    first = latest[0]
    other = next((row for row in latest if normalized(row["status"]) != normalized(first["status"])), None)
    if other is not None:
        return document_result("document_status", latest, conflicts=[(first["source_id"], other["source_id"])])
    if normalized(first["status"]) != normalized(expected):
        return document_result("document_status", latest)
    return document_result(rows=latest)


def comparison(check: dict) -> dict:
    rows = check["rows"]
    if len(rows) != 2 or any(not nonempty(row.get(field)) for row in rows for field in COMPARISON_FIELDS):
        return document_result("document_comparison", rows)
    left, right = rows
    target = check.get("target")
    different = []
    for field in COMPARISON_FIELDS:
        labels = {normalized(left[field]), normalized(right[field])}
        if target is not None:
            labels.add(normalized(target[field]))
        if len(labels) != 1:
            different.append(field)
    result = document_result("document_comparison" if different else None, rows, different_fields=different)
    if target is not None and different:
        result["verification_request"] = "Request two observations that match the specified target in all differing fields."
    return result


def resolve_document_check(check: dict) -> dict:
    return dated_status(check) if check["kind"] == "status_at_date" else comparison(check)


def packet_conflicts(packet: dict, sources: dict) -> list | None:
    conflicts = packet.get("conflicts", [])
    if not isinstance(conflicts, list) or any(
        not isinstance(pair, list) or len(pair) != 2
        or not all(isinstance(source_id, str) and source_id in sources for source_id in pair)
        or pair[0] == pair[1] for pair in conflicts
    ):
        return None
    return conflicts


def decide_document(packet: object) -> dict:
    """Return a document result using trusted packet fields, before generation."""
    sources = packet_sources(packet)
    if sources is None:
        return document_result("packet")
    check = packet.get("document_check")
    conflicts = packet_conflicts(packet, sources)
    if conflicts is None or not valid_document_check(check, sources):
        return document_result("packet")
    if conflicts:
        return document_result("conflict", conflicts=conflicts)
    if check is None:
        return document_result("document_check_missing")
    context = {field: check[field] for field in ("kind", "entity", "required_status", "decision_date")
               if nonempty(check.get(field))}
    if check["kind"] == "comparison" and "target" in check:
        context["target"] = check["target"]
    return {**resolve_document_check(check), "check": context, "evidence_mode": packet["evidence_mode"]}


def result(candidate: dict | None, issues: list[str], conflicts: list | None = None) -> dict:
    return {"release": "REVIEW" if issues else "PASS",
            "issues": [{"code": code, "request": ISSUES[code]} for code in dict.fromkeys(issues)],
            "declared_conflicts": conflicts or [],
            "answer": None if issues else candidate}


def check_response(packet: object, candidate: object) -> dict:
    """Return PASS with the response or REVIEW with a concrete verification request."""
    sources = packet_sources(packet)
    if sources is None:
        return result(None, ["packet"])
    document_check = packet.get("document_check")
    if not valid_document_check(document_check, sources):
        return result(None, ["packet"])
    conflicts = packet_conflicts(packet, sources)
    if conflicts is None:
        return result(None, ["packet"])

    if (not isinstance(candidate, dict) or set(candidate) !=
            {"status", "mechanism", "evidence_mode", "citations", "requested_record"}
            or candidate.get("status") not in STATUSES or not nonempty(candidate.get("mechanism"))
            or candidate.get("evidence_mode") != packet["evidence_mode"]
            or not isinstance(candidate.get("citations"), list)):
        return result(None, ["answer"], conflicts)

    issues = []
    cited = set()
    for citation in candidate["citations"]:
        if not isinstance(citation, dict) or set(citation) != {"source_id", "quote"}:
            issues.append("citation")
            continue
        source_id, quote = citation["source_id"], citation["quote"]
        if (not nonempty(source_id) or source_id not in sources or source_id in cited
                or not nonempty(quote) or quote not in sources[source_id]["text"]):
            issues.append("citation")
            continue
        cited.add(source_id)

    status = candidate["status"]
    if status == "SUPPORTED" and not cited:
        issues.append("citation")
    if set(SOURCE_ID.findall(candidate["mechanism"])) - cited:
        issues.append("mechanism_reference")
    if ((status == "CONFLICT" and len(cited) < 2) or
            (conflicts and (status != "CONFLICT" or any(set(pair) - cited for pair in conflicts)))):
        issues.append("conflict")
    if status == "SUPPORTED" and document_check is not None:
        decision = resolve_document_check(document_check)
        if decision["reason"] is not None:
            issues.append(decision["reason"])
        elif document_check["kind"] == "status_at_date" and not cited.intersection(decision["source_ids"]):
            issues.append("document_source")
        elif document_check["kind"] == "comparison" and not set(decision["source_ids"]) <= cited:
            issues.append("document_source")
    issues.extend(request_issues(candidate["requested_record"], sources, required=status != "SUPPORTED"))
    return result(candidate, issues, conflicts)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--decide", action="store_true", help="read a source packet and decide without a model")
    args = parser.parse_args()
    try:
        document = json.load(sys.stdin)
    except (OSError, ValueError):
        document = None
    if args.decide:
        checked = decide_document(document)
    elif isinstance(document, dict):
        checked = check_response(document.get("packet"), document.get("candidate"))
    else:
        checked = result(None, ["packet"])
    print(json.dumps(checked, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
