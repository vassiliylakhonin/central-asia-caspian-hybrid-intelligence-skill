"""Collect or replay the checks on open responses to synthetic evidence packets."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import urllib.request


HERE = Path(__file__).resolve().parent
CARDS = HERE.parent / "routed-context/cards.json"
MODELS = ("qwen2.5-1.5b-instruct-q4_k_m", "gemma-3-4b-it-q4_k_m")
ARMS = ("packet_only", "compact")
STATUSES = ("SUPPORTED", "NEEDS_RECORD", "CONFLICT")
MODE = "illustrative source packet"
STRING = {"type": "string"}
SCHEMA = {
    "type": "object", "additionalProperties": False,
    "required": ["status", "mechanism", "next_record", "evidence_mode", "citations"],
    "properties": {
        "status": {"type": "string", "enum": list(STATUSES)},
        "mechanism": STRING, "next_record": STRING, "evidence_mode": STRING,
        "citations": {"type": "array", "minItems": 1, "maxItems": 2, "items": {
            "type": "object", "additionalProperties": False, "required": ["record_id", "quote"],
            "properties": {"record_id": STRING, "quote": STRING},
        }},
    },
}
CHECKS = ("valid_format", "status", "evidence_mode", "verbatim_citations", "required_anchors", "next_record", "all_checks")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def prepare(cases, compact_guide, cards, common):
    for case in cases:
        packet = "\n".join(f"{name}: {text}" for name, text in case["records"].items())
        user = (f"Topic supplied by caller: {case['topic']}\nEvidence mode: {MODE}\n\n"
                f"{case['request']}\n\nFictional source packet:\n{packet}")
        for arm in ARMS:
            system = common
            if arm == "compact":
                system += f"\n\nCompact mode instructions:\n{compact_guide}\n\nSelected regional reference:\n{cards[case['topic']]}"
            yield case, arm, [{"role": "system", "content": system}, {"role": "user", "content": user}]


def digest(messages):
    return sha256(json.dumps(messages, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()


def collect(model, port, output, prepared):
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    with output.open("x", encoding="utf-8") as file:
        for case, arm, messages in prepared:
            payload = {"model": model, "messages": messages, "temperature": 0, "seed": 20261206,
                       "max_tokens": 300, "response_format": {"type": "json_schema", "json_schema": {
                           "name": "source_packet_response", "strict": True, "schema": SCHEMA,
                       }}}
            request = urllib.request.Request(f"http://127.0.0.1:{port}/v1/chat/completions",
                                             data=json.dumps(payload).encode(),
                                             headers={"Content-Type": "application/json"})
            with opener.open(request, timeout=360) as response:
                result = json.load(response)
            row = {"case": case["id"], "arm": arm, "prompt_sha256": digest(messages), "response": result}
            file.write(json.dumps(row, ensure_ascii=False) + "\n")
            file.flush()


def parse(response):
    reply = response["choices"][0]
    if reply["finish_reason"] != "stop":
        return None
    try:
        value = json.loads(reply["message"]["content"])
    except (TypeError, ValueError):
        return None
    if not isinstance(value, dict) or set(value) != set(SCHEMA["required"]):
        return None
    if value["status"] not in STATUSES or any(not isinstance(value[field], str) or not value[field].strip()
                                              for field in ("mechanism", "next_record", "evidence_mode")):
        return None
    citations = value["citations"]
    if not isinstance(citations, list) or not 1 <= len(citations) <= 2 or not all(
        isinstance(item, dict) and set(item) == {"record_id", "quote"}
        and all(isinstance(text, str) and text.strip() for text in item.values()) for item in citations
    ):
        return None
    return value


def checks(case, answer):
    if answer is None:
        return dict.fromkeys(CHECKS, False)
    cited = {item["record_id"]: item["quote"] for item in answer["citations"]}
    sources = case["records"]
    key = case["key"]
    quotes_ok = len(cited) == len(answer["citations"]) and all(name in sources and quote in sources[name]
                                                              for name, quote in cited.items())
    next_record = answer["next_record"].casefold()
    result = {"valid_format": True, "status": answer["status"] == key["status"],
              "evidence_mode": answer["evidence_mode"] == MODE, "verbatim_citations": quotes_ok,
              "required_anchors": quotes_ok and all(anchor in cited.get(name, "")
                                                    for name, anchor in key["citations"].items()),
              "next_record": all(any(term in next_record for term in group) for group in key["next_record"])}
    return {**result, "all_checks": all(result.values())}


def score(model, ledger, prepared):
    records = [json.loads(line) for line in ledger.read_text().splitlines()]
    if [(row["case"], row["arm"]) for row in records] != [(case["id"], arm) for case, arm, _ in prepared]:
        raise ValueError(f"{model}: expected one reply for each case and arm in fixture order")
    rows = {arm: [] for arm in ARMS}
    for (case, arm, messages), entry in zip(prepared, records):
        response = entry["response"]
        if entry["prompt_sha256"] != digest(messages) or response["model"] != model:
            raise ValueError(f"{model}: unexpected prompt digest or model for {case['id']}/{arm}")
        answer = parse(response)
        rows[arm].append({"id": case["id"], "expected_status": case["key"]["status"], "answer": answer,
                          "checks": checks(case, answer), "usage": response["usage"],
                          "finish_reason": response["choices"][0]["finish_reason"]})
    return {arm: {"totals": {check: sum(row["checks"][check] for row in results) for check in CHECKS},
                  "cases": results} for arm, results in rows.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--model", choices=MODELS)
    parser.add_argument("--port", type=int)
    args = parser.parse_args()
    cases = read(HERE / "cases.json")["cases"]
    instructions = read(HERE / "instructions.json")
    prepared = list(prepare(cases, instructions["compact_guide"], read(CARDS)["topics"], instructions["common"]))
    if args.model:
        if not args.port:
            parser.error("collection needs --port")
        collect(args.model, args.port, args.directory / f"{args.model}.jsonl", prepared)
        return
    models = {model: score(model, args.directory / f"{model}.jsonl", prepared) for model in MODELS}
    print(json.dumps({"cases_per_arm": len(cases), "models": models}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
