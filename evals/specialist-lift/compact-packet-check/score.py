"""Replay the compact packet check against a frozen set of candidate responses."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys
import urllib.request


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
from scripts.check_compact_packet import check_response


MODELS = ("qwen2.5-1.5b-instruct-q4_k_m", "gemma-3-4b-it-q4_k_m")
MODE = "illustrative source packet"
STRING = {"type": "string"}


def object_schema(properties):
    return {"type": "object", "additionalProperties": False, "required": list(properties),
            "properties": properties}


SCHEMA = object_schema({
    "status": {"type": "string", "enum": ["SUPPORTED", "NEEDS_RECORD", "CONFLICT"]},
    "mechanism": STRING, "evidence_mode": STRING,
    "citations": {"type": "array", "maxItems": 2, "items": object_schema({"source_id": STRING, "quote": STRING})},
    "requested_record": object_schema({"record_type": STRING, "period_or_scope": STRING,
                                        "required_fields": {"type": "array", "minItems": 1, "items": STRING}}),
})


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def prepared(cases, instructions, cards):
    for case in cases:
        packet = {"evidence_mode": MODE, "sources": case["sources"], "conflicts": case.get("conflicts", [])}
        system = f"{instructions}\n\nSelected reference:\n{cards[case['topic']]}"
        question = f"Topic: {case['topic']}\n{case['request']}\n\nSource packet:\n{json.dumps(packet, ensure_ascii=False)}"
        messages = [{"role": "system", "content": system}, {"role": "user", "content": question}]
        yield case, packet, messages


def digest(messages):
    return sha256(json.dumps(messages, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()


def collect(model, port, ledger, requests):
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    with ledger.open("x", encoding="utf-8") as file:
        for case, _, messages in requests:
            payload = {"model": model, "messages": messages, "temperature": 0, "seed": 20261206,
                       "max_tokens": 320, "response_format": {"type": "json_schema", "json_schema": {
                           "name": "compact_packet_candidate", "strict": True, "schema": SCHEMA,
                       }}}
            post = urllib.request.Request(f"http://127.0.0.1:{port}/v1/chat/completions",
                                          data=json.dumps(payload).encode(),
                                          headers={"Content-Type": "application/json"})
            with opener.open(post, timeout=360) as response:
                raw = json.load(response)
            file.write(json.dumps({"case": case["id"], "prompt_sha256": digest(messages), "response": raw},
                                  ensure_ascii=False) + "\n")
            file.flush()


def candidate(response):
    reply = response["choices"][0]
    if reply["finish_reason"] != "stop":
        return None
    try:
        value = json.loads(reply["message"]["content"])
    except (TypeError, ValueError):
        return None
    return value if isinstance(value, dict) else None


def reference_key(case, answer):
    """Independent fixture criteria for the three content checks."""
    if not answer:
        return {"status": False, "anchors": False, "record_terms": False}
    key = case["key"]
    records = {source["source_id"]: source["text"] for source in case["sources"]}
    citations = answer.get("citations")
    if not isinstance(citations, list):
        citations = []
    quoted = {item["source_id"]: item["quote"] for item in citations if isinstance(item, dict)
              and isinstance(item.get("source_id"), str) and isinstance(item.get("quote"), str)}
    anchors = all(anchor in quoted.get(source_id, "") and quoted[source_id] in records[source_id]
                  for source_id, anchor in key["anchors"].items())
    request = answer.get("requested_record")
    parts = []
    if isinstance(request, dict):
        parts = [request.get("record_type"), request.get("period_or_scope")]
        if isinstance(request.get("required_fields"), list):
            parts.extend(request["required_fields"])
    text = " ".join(part.casefold() for part in parts if isinstance(part, str))
    return {"status": answer.get("status") == key["status"], "anchors": anchors,
            "record_terms": all(any(term in text for term in group) for group in key["record_terms"])}


def summarize(rows):
    passed = [row for row in rows if row["release"] == "PASS"]
    held = [row for row in rows if row["release"] == "REVIEW"]
    return {"attempts": len(rows), "raw_key_misses": sum(row["misses_fixture_key"] for row in rows),
            "passed": len(passed), "key_misses_passed": sum(row["misses_fixture_key"] for row in passed),
            "key_misses_held": sum(row["misses_fixture_key"] for row in held),
            "key_matches_held": sum(not row["misses_fixture_key"] for row in held),
            "review_reasons": dict(sorted(Counter(issue["code"] for row in held for issue in row["review_issues"]).items())),
            "cases": rows}


def score(model, ledger, requests):
    records = [json.loads(line) for line in ledger.read_text().splitlines()]
    if [row["case"] for row in records] != [case["id"] for case, _, _ in requests]:
        raise ValueError(f"{model}: expected one reply per frozen case in fixture order")
    rows = []
    trusted_mode_rows = []
    for (case, packet, messages), entry in zip(requests, records):
        response = entry["response"]
        if entry["prompt_sha256"] != digest(messages) or response["model"] != model:
            raise ValueError(f"{model}: unexpected prompt digest or model for {case['id']}")
        answer = candidate(response)
        key_results = reference_key(case, answer)
        checked = check_response(packet, answer)
        rows.append({"id": case["id"], "candidate": answer, "key_checks": key_results,
                     "misses_fixture_key": not all(key_results.values()), "release": checked["release"],
                     "review_issues": checked["issues"], "finish_reason": response["choices"][0]["finish_reason"]})

        # Sensitivity only. Recheck saved content with caller-owned transport metadata.
        with_mode = None if answer is None else {**answer, "evidence_mode": packet["evidence_mode"]}
        trusted = check_response(packet, with_mode)
        trusted_mode_rows.append({"id": case["id"], "misses_fixture_key": not all(key_results.values()),
                                  "release": trusted["release"], "review_issues": trusted["issues"]})
    return {**summarize(rows), "packet_mode_sensitivity": summarize(trusted_mode_rows)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--model", choices=MODELS)
    parser.add_argument("--port", type=int)
    args = parser.parse_args()
    cases = read(HERE / "cases.json")["cases"]
    cards = read(HERE.parent / "routed-context/cards.json")["topics"]
    requests = list(prepared(cases, read(HERE / "instructions.json")["system"], cards))
    if args.model:
        if not args.port:
            parser.error("collection needs --port")
        collect(args.model, args.port, args.directory / f"{args.model}.jsonl", requests)
        return
    models = {model: score(model, args.directory / f"{model}.jsonl", requests) for model in MODELS}
    print(json.dumps({"models": models}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
