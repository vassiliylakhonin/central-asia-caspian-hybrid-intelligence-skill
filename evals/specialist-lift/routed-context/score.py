"""Collect or replay fixed-key selections with routed regional context."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import sys


HERE = Path(__file__).resolve().parent
PILOT = HERE.parent / "runs/2026-12-06-local"
MODELS = ("qwen2.5-1.5b-instruct-q4_k_m", "gemma-3-4b-it-q4_k_m")
ARMS = "ABC"
LABELS = "123"
FIELDS = ("mechanism", "evidence")


def read(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def digest(prompt):
    return sha256(prompt.encode("utf-8")).hexdigest()


def prepared(cases, cards):
    for case in cases:
        for field in FIELDS:
            order = list(range(3))
            Random(f"20261207/{case['id']}/{field}").shuffle(order)
            key = LABELS[order.index(case["key"][field])]
            instruction = {"mechanism": "Choose the most supportable mechanism.",
                           "evidence": "Choose the record or observations most diagnostic for the decision."}[field]
            options = [f"{label}. {case[field][index]}" for label, index in zip(LABELS, order)]
            question = "\n".join([case["scenario"], "", instruction, *options,
                                  'Return only JSON with the chosen option in the "choice" field.'])
            horizontal = cards["horizontal"]
            regional = cards["topics"][case["topic"]]
            for arm, context in zip(ARMS, ([], [horizontal], [horizontal, regional])):
                yield case["id"], field, arm, key, "\n\n---\n\n".join([*context, question])


def collect(model, port, output, requests):
    sys.path.insert(0, str(PILOT))
    from run_local import object_schema, request

    schema = object_schema({"choice": {"type": "string", "enum": list(LABELS)}})
    with output.open("x", encoding="utf-8") as file:
        for case, field, arm, _, prompt in requests:
            response = request(port, model, prompt, 48, schema)
            entry = {"case": case, "field": field, "arm": arm, "prompt_sha256": digest(prompt),
                     "response": response}
            file.write(json.dumps(entry, ensure_ascii=False) + "\n")
            file.flush()


def choice(response):
    reply = response["choices"][0]
    if reply["finish_reason"] != "stop":
        return None
    try:
        value = json.loads(reply["message"]["content"])
    except (TypeError, ValueError):
        return None
    if isinstance(value, dict) and set(value) == {"choice"} and value["choice"] in list(LABELS):
        return value["choice"]
    return None


def score_model(model, path, cases, requests):
    records = [json.loads(line) for line in path.read_text().splitlines()]
    if [(row["case"], row["field"], row["arm"]) for row in records] != [item[:3] for item in requests]:
        raise ValueError(f"{model}: expected one response per case, field and condition in manifest order")
    rows = {item["id"]: {"control": item.get("control", False),
                         "arms": {arm: {} for arm in ARMS}} for item in cases}
    for (case, field, arm, key, prompt), row in zip(requests, records):
        response = row["response"]
        if row["prompt_sha256"] != digest(prompt) or response["model"] != model:
            raise ValueError(f"{model}: unexpected prompt hash or model receipt for {case}/{field}/{arm}")
        observed = choice(response)
        rows[case]["arms"][arm][field] = {
            "expected": key, "choice": observed, "correct": observed == key,
            "prompt_tokens": response["usage"]["prompt_tokens"],
            "finish_reason": response["choices"][0]["finish_reason"],
        }
    regional = [row["arms"] for row in rows.values() if not row["control"]]
    controls = [row["arms"] for row in rows.values() if row["control"]]
    totals = {arm: {field: sum(row[arm][field]["correct"] for row in regional) for field in FIELDS}
              for arm in ARMS}
    stable_controls = all(sum(row["C"][field]["correct"] for field in FIELDS) >=
                          sum(row["B"][field]["correct"] for field in FIELDS) for row in controls)
    gate = (sum(totals["C"].values()) > sum(totals["B"].values()) and
            totals["C"]["evidence"] >= totals["B"]["evidence"] and stable_controls)
    return {"regional_points_per_field": len(regional), "regional_totals": totals,
            "control_cases_stable": stable_controls, "passes_gate": gate, "cases": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="directory holding the model ledgers")
    parser.add_argument("--model", choices=MODELS, help="collect this model's ledger")
    parser.add_argument("--port", type=int)
    args = parser.parse_args()
    cases = read("cases.json")["cases"]
    requests = list(prepared(cases, read("cards.json")))
    if args.model:
        if not args.port:
            parser.error("collection needs --port")
        collect(args.model, args.port, args.directory / f"{args.model}.jsonl", requests)
        return
    results = {model: score_model(model, args.directory / f"{model}.jsonl", cases, requests)
               for model in MODELS}
    print(json.dumps({"passes_gate_both_models": all(row["passes_gate"] for row in results.values()),
                      "models": results}, indent=2))


if __name__ == "__main__":
    main()
