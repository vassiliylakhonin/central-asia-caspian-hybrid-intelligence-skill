"""Run or replay a structured three-condition regional transfer screen."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
PILOT = HERE.parent / "runs/2026-12-06-local"
MODEL = "qwen2.5-1.5b-instruct-q4_k_m"
CONDITIONS = "ABC"
FIELDS = ("mechanism", "evidence")
BUDGET = 80


def prepare(cases):
    horizontal = (PILOT / "inputs/horizontal.md").read_text()
    regional = (HERE / "regional.md").read_text()
    for case in cases:
        prompt = [case["scenario"], "Choose the best mechanism and the most diagnostic evidence. Return the two option labels as JSON."]
        for field in FIELDS:
            prompt.extend([field.capitalize(), *(f"{label}. {text}" for label, text in case[field].items())])
        question = "\n".join(prompt)
        for condition, refs in zip(CONDITIONS, ([], [horizontal], [horizontal, regional])):
            yield case, condition, "\n\n---\n\n".join([*refs, question])


def generate(prepared, port, ledger):
    sys.path.insert(0, str(PILOT))
    from run_local import object_schema, request

    labels = {"type": "string", "enum": list(CONDITIONS)}
    schema = object_schema(dict.fromkeys(FIELDS, labels))
    with ledger.open("x", encoding="utf-8") as file:
        for case, condition, prompt in prepared:
            response = request(port, MODEL, prompt, BUDGET, schema)
            record = {"case": case["id"], "condition": condition,
                      "prompt_sha256": sha256(prompt.encode()).hexdigest(), "response": response}
            file.write(json.dumps(record, ensure_ascii=False) + "\n")
            file.flush()


def selected(response):
    choice = response["choices"][0]
    if choice["finish_reason"] != "stop":
        return {}
    try:
        data = json.loads(choice["message"]["content"])
    except (TypeError, ValueError):
        return {}
    if not isinstance(data, dict) or set(data) != set(FIELDS) or any(value not in list(CONDITIONS) for value in data.values()):
        return {}
    return data


def score(prepared, ledger):
    records = [json.loads(line) for line in ledger.read_text().splitlines()]
    if [(row["case"], row["condition"]) for row in records] != [(case["id"], arm) for case, arm, _ in prepared]:
        raise ValueError("every case and condition needs exactly one response in manifest order")
    rows = {}
    for (case, condition, prompt), row in zip(prepared, records):
        response = row["response"]
        if row["prompt_sha256"] != sha256(prompt.encode()).hexdigest() or response["model"] != MODEL:
            raise ValueError(f"unexpected prompt digest or model for {case['id']} {condition}")
        observed = selected(response)
        results = rows.setdefault(case["id"], {"control": case.get("control", False), "expected": case["expected"], "conditions": {}})
        results["conditions"][condition] = {"selection": observed, "valid": bool(observed),
            "correct": sum(observed.get(field) == case["expected"][field] for field in FIELDS),
            "tokens": response["usage"], "finish_reason": response["choices"][0]["finish_reason"]}
    totals = {arm: sum(row["conditions"][arm]["correct"] for row in rows.values() if not row["control"]) for arm in CONDITIONS}
    return {"totals_excluding_control": totals, "available_points": 2 * sum(not row["control"] for row in rows.values()), "cases": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ledger", type=Path)
    parser.add_argument("--port", type=int)
    args = parser.parse_args()
    cases = json.loads((HERE / "cases.json").read_text())["cases"]
    prepared = list(prepare(cases))
    if args.port is not None:
        generate(prepared, args.port, args.ledger)
    print(json.dumps(score(prepared, args.ledger), indent=2))


if __name__ == "__main__":
    main()
