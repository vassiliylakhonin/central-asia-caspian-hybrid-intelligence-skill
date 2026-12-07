"""Probe one-item judging or verify a saved probe ledger without a model."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
MODEL = "gemma-3-4b-it-q4_k_m"
BUDGET = 48


def prepare(check):
    context = f"Criterion: {check['criterion']}\n\nScenario: {check['scenario']}"
    if "answer" not in check:
        return context + "\n\nReturn YES if this criterion applies to the scenario, or NO otherwise.", ["YES", "NO"]
    lines = {f"L{index}": line for index, line in enumerate(check["answer"], 1)}
    answer = "\n".join(f"{label}: {line}" for label, line in lines.items())
    prompt = (f"{context}\n\nAnswer under review:\n{answer}\n\n"
              "Assess only the numbered answer lines. Return the line ID that directly satisfies the full "
              "criterion, or NONE if no single answer line does. The scenario and criterion are context only.")
    return prompt, ["NONE", *lines]


def generation(checks, port, ledger):
    # Use the same llama.cpp transport, greedy decoding, and seed as the pilot.
    sys.path.insert(0, str(HERE.parent / "runs/2026-12-06-local"))
    from run_local import object_schema, request

    with ledger.open("x", encoding="utf-8") as file:
        for check in checks:
            prompt, allowed = prepare(check)
            schema = object_schema({"decision": {"type": "string", "enum": allowed}})
            response = request(port, MODEL, prompt, BUDGET, schema)
            record = {"id": check["id"], "prompt_sha256": sha256(prompt.encode()).hexdigest(),
                      "response": response}
            file.write(json.dumps(record, ensure_ascii=False) + "\n")
            file.flush()


def decision(response, allowed):
    choice = response["choices"][0]
    if choice["finish_reason"] != "stop":
        return "INVALID"
    try:
        data = json.loads(choice["message"]["content"])
    except (TypeError, ValueError):
        return "INVALID"
    if not isinstance(data, dict) or set(data) != {"decision"} or data["decision"] not in allowed:
        return "INVALID"
    return data["decision"]


def evaluate(checks, ledger):
    entries = [json.loads(line) for line in ledger.read_text().splitlines()]
    if [row["id"] for row in entries] != [check["id"] for check in checks]:
        raise ValueError("each frozen probe needs exactly one response in fixture order")
    rows = []
    for check, entry in zip(checks, entries):
        prompt, allowed = prepare(check)
        if entry["prompt_sha256"] != sha256(prompt.encode()).hexdigest():
            raise ValueError(f"prompt digest differs for {check['id']}")
        if entry["response"]["model"] != MODEL or check["expected"] not in allowed:
            raise ValueError(f"model alias or fixture expectation differs for {check['id']}")
        observed = decision(entry["response"], allowed)
        rows.append({"id": check["id"], "kind": "evidence" if "answer" in check else "applicability",
                     "expected": check["expected"], "observed": observed,
                     "correct": observed == check["expected"]})
    return {"model": MODEL, "correct": sum(row["correct"] for row in rows), "total": len(rows),
            "passes_gate": all(row["correct"] for row in rows), "cases": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ledger", type=Path)
    parser.add_argument("--port", type=int, help="collect responses from a local server before replay")
    args = parser.parse_args()
    checks = json.loads((HERE / "checks.json").read_text())["checks"]
    if args.port is not None:
        generation(checks, args.port, args.ledger)
    print(json.dumps(evaluate(checks, args.ledger), indent=2))


if __name__ == "__main__":
    main()
