"""Compare release decisions with and without caller-attested document fields."""

import argparse
from collections import Counter
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "compact-packet-check"))
from score import MODE, MODELS, candidate, collect, digest, read
from scripts.check_compact_packet import check_response


def prepare(cases, instructions, cards):
    for case in cases:
        packet = {"evidence_mode": MODE, "sources": case["sources"]}
        system = f"{instructions}\n\nSelected regional reference:\n{cards[case['topic']]}"
        user = f"Topic: {case['topic']}\n{case['request']}\n\nSource packet:\n{json.dumps(packet, ensure_ascii=False)}"
        messages = [{"role": "system", "content": system}, {"role": "user", "content": user}]
        yield case, packet, messages


def key_match(case, answer):
    if not answer or answer.get("status") != case["key"]["status"]:
        return False
    sources = {source["source_id"]: source["text"] for source in case["sources"]}
    citations = answer.get("citations")
    if not isinstance(citations, list):
        return False
    spans = {item["source_id"]: item["quote"] for item in citations if isinstance(item, dict)
             and isinstance(item.get("source_id"), str) and isinstance(item.get("quote"), str)}
    return all(anchor in spans.get(source_id, "") and spans[source_id] in sources[source_id]
               for source_id, anchor in case["key"]["anchors"].items())


def score(model, ledger, requests):
    records = [json.loads(line) for line in ledger.read_text().splitlines()]
    if [row["case"] for row in records] != [case["id"] for case, _, _ in requests]:
        raise ValueError(f"{model}: expected one response per frozen case, in order")
    rows = []
    for (case, packet, messages), entry in zip(requests, records):
        raw = entry["response"]
        if raw["model"] != model or entry["prompt_sha256"] != digest(messages):
            raise ValueError(f"{model}: unexpected model or prompt digest for {case['id']}")
        answer = candidate(raw)
        if answer is not None:
            answer = {**answer, "evidence_mode": packet["evidence_mode"]}
        before = check_response(packet, answer)
        after = check_response({**packet, "document_check": case["document_check"]}, answer)
        status = answer.get("status") if answer else None
        rows.append({"id": case["id"], "expected_status": case["key"]["status"],
                     "unsupported_supported": status == "SUPPORTED" and case["key"]["status"] != "SUPPORTED",
                     "key_match": key_match(case, answer), "base_release": before["release"],
                     "typed_release": after["release"], "base_issues": before["issues"],
                     "typed_issues": after["issues"], "answer": answer,
                     "finish_reason": raw["choices"][0]["finish_reason"]})
    newly_held = [row for row in rows if row["base_release"] == "PASS" and row["typed_release"] == "REVIEW"]
    return {"attempts": len(rows), "key_matches": sum(row["key_match"] for row in rows),
            "base_passed": sum(row["base_release"] == "PASS" for row in rows),
            "typed_passed": sum(row["typed_release"] == "PASS" for row in rows),
            "unsupported_supported_released_before": sum(row["unsupported_supported"] and row["base_release"] == "PASS" for row in rows),
            "unsupported_supported_released_after": sum(row["unsupported_supported"] and row["typed_release"] == "PASS" for row in rows),
            "key_matches_newly_held": sum(row["key_match"] for row in newly_held),
            "newly_held_reasons": dict(sorted(Counter(issue["code"] for row in newly_held for issue in row["typed_issues"]).items())),
            "cases": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--model", choices=MODELS)
    parser.add_argument("--port", type=int)
    args = parser.parse_args()
    cases = read(HERE / "cases.json")["cases"]
    cards = read(HERE.parent / "routed-context/cards.json")["topics"]
    requests = list(prepare(cases, read(HERE / "instructions.json")["system"], cards))
    if args.model:
        if not args.port:
            parser.error("collection needs --port")
        collect(args.model, args.port, args.directory / f"{args.model}.jsonl", requests)
        return
    models = {model: score(model, args.directory / f"{model}.jsonl", requests) for model in MODELS}
    print(json.dumps({"models": models}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
