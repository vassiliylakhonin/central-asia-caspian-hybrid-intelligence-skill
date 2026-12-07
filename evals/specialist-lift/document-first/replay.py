"""Compare candidate-first release and document-first decisions offline."""

import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "typed-document-checks"
sys.path.insert(0, str(HERE.parents[2]))
from scripts.check_compact_packet import check_response, decide_document


MODE = "illustrative source packet"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def fixture_candidate(case):
    status = case["candidate_status"]
    request = None if status == "SUPPORTED" else {
        "record_type": "authoritative decision record", "required_fields": ["effective date and scope"],
        "period_or_scope": "the decision cutoff",
    }
    return {"status": status, "mechanism": "Scripted candidate for the release comparison.",
            "evidence_mode": MODE, "requested_record": request,
            "citations": [{"source_id": row["source_id"], "quote": row["text"]} for row in case["sources"]]}


def compare(case, candidate, expected, exact):
    packet = {"evidence_mode": MODE, "sources": case["sources"], "document_check": case["document_check"]}
    checked = check_response(packet, candidate)
    candidate_status = candidate.get("status") if candidate else None
    before = candidate_status if checked["release"] == "PASS" else "REVIEW"
    after = decide_document(packet)
    if exact:
        match = all(after[field] == value for field, value in expected.items())
    else:
        match = after["status"] == expected["status"] and set(expected["anchors"]) <= set(after["source_ids"])
    return {"id": case["id"], "expected_status": expected["status"], "candidate_status": candidate_status,
            "candidate_first_status": before, "candidate_first_issues": checked["issues"],
            "document_first": after, "document_result_matches": match}


def summarize(cases):
    return {"cases": len(cases),
            "unnecessary_requests_before": sum(row["expected_status"] == "SUPPORTED" and
                                                 row["candidate_first_status"] == "NEEDS_RECORD" for row in cases),
            "unnecessary_requests_after": sum(row["expected_status"] == "SUPPORTED" and
                                                row["document_first"]["status"] == "NEEDS_RECORD" for row in cases),
            "unsupported_flags_received": sum(row["expected_status"] != "SUPPORTED" and
                                               row["candidate_status"] == "SUPPORTED" for row in cases),
            "unsupported_confirmations_before": sum(row["expected_status"] != "SUPPORTED" and
                                                      row["candidate_first_status"] == "SUPPORTED" for row in cases),
            "unsupported_confirmations_after": sum(row["expected_status"] != "SUPPORTED" and
                                                     row["document_first"]["status"] == "SUPPORTED" for row in cases),
            "reviews_before": sum(row["candidate_first_status"] == "REVIEW" for row in cases),
            "matches_after": sum(row["document_result_matches"] for row in cases), "results": cases}


def main():
    fixtures = read(HERE / "cases.json")["cases"]
    scripted = [compare(case, fixture_candidate(case), case["expected"], exact=True) for case in fixtures]
    prior_cases = {case["id"]: case for case in read(PREVIOUS / "cases.json")["cases"]}
    previous = read(PREVIOUS / "report.json")["models"]
    archived = {}
    for model, report in previous.items():
        rows = []
        for row in report["cases"]:
            case = prior_cases[row["id"]]
            rows.append(compare(case, row["answer"], case["key"], exact=False))
        archived[model] = summarize(rows)
    print(json.dumps({"scripted_fixtures": summarize(scripted), "archived_model_replies": archived},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
