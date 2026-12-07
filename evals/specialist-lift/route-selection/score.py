"""Collect and replay automatic route choices against frozen keys."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
PILOT = HERE.parent / "runs/2026-12-06-local"
MODELS = ("qwen2.5-1.5b-instruct-q4_k_m", "gemma-3-4b-it-q4_k_m")
VARIANTS = ("catalog", "boundaries")
ROUTES = ("maritime", "ownership", "banking", "customs", "geography", "scope", "full", "none")
CLASSES = ("compact", "full", "none")


def digest(text):
    return sha256(text.encode("utf-8")).hexdigest()


def route_class(route):
    return route if route in {"full", "none", "invalid"} else "compact"


def prepare(cases, prompts):
    for case in cases:
        for variant in VARIANTS:
            instruction = prompts["catalog"]
            if variant == "boundaries":
                instruction = f"{instruction}\n\n{prompts['boundaries']}"
            quoted = json.dumps(case["request"], ensure_ascii=False)
            yield case, variant, f"{instruction}\n\nUser request: {quoted}"


def collect(model, port, output, requests):
    sys.path.insert(0, str(PILOT))
    from run_local import object_schema, request

    schema = object_schema({"route": {"type": "string", "enum": list(ROUTES)}})
    with output.open("x", encoding="utf-8") as file:
        for case, variant, prompt in requests:
            response = request(port, model, prompt, 48, schema)
            row = {"case": case["id"], "variant": variant, "prompt_sha256": digest(prompt),
                   "response": response}
            file.write(json.dumps(row, ensure_ascii=False) + "\n")
            file.flush()


def selected(response):
    choice = response["choices"][0]
    if choice["finish_reason"] != "stop":
        return "invalid"
    try:
        value = json.loads(choice["message"]["content"])
    except (TypeError, ValueError):
        return "invalid"
    if isinstance(value, dict) and set(value) == {"route"} and value["route"] in ROUTES:
        return value["route"]
    return "invalid"


def summarize(rows):
    classes = {kind: [row for row in rows if route_class(row["expected"]) == kind] for kind in CLASSES}
    full_misses = [row["id"] for row in classes["full"] if not row["exact"]]
    per_class = {kind: {"correct": sum(row["exact"] for row in subset), "total": len(subset)}
                 for kind, subset in classes.items()}
    per_language = {language: {"correct": sum(row["exact"] for row in rows if row["language"] == language),
                               "total": sum(row["language"] == language for row in rows)}
                    for language in sorted({row["language"] for row in rows})}
    confusions = Counter(f"{route_class(row['expected'])}->{route_class(row['observed'])}" for row in rows)
    return {"exact": sum(row["exact"] for row in rows),
            "mode_correct": sum(route_class(row["expected"]) == route_class(row["observed"]) for row in rows),
            "total": len(rows), "per_class": per_class, "per_language": per_language,
            "full_misses": full_misses, "mode_counts": dict(sorted(confusions.items())),
            "passes_gate": not full_misses and all(count["correct"] >= 7 for count in per_class.values()),
            "cases": rows}


def score(model, ledger, requests):
    records = [json.loads(line) for line in ledger.read_text().splitlines()]
    if [(row["case"], row["variant"]) for row in records] != [(case["id"], variant) for case, variant, _ in requests]:
        raise ValueError(f"{model}: expected one response for each case and variant in fixture order")
    rows = {variant: [] for variant in VARIANTS}
    for (case, variant, prompt), record in zip(requests, records):
        response = record["response"]
        if record["prompt_sha256"] != digest(prompt) or response["model"] != model:
            raise ValueError(f"{model}: unexpected prompt digest or model for {case['id']}/{variant}")
        observed = selected(response)
        rows[variant].append({"id": case["id"], "language": case["language"], "expected": case["expected"],
                              "observed": observed, "exact": observed == case["expected"],
                              "input_tokens": response["usage"]["prompt_tokens"],
                              "finish_reason": response["choices"][0]["finish_reason"]})
    return {variant: summarize(rows[variant]) for variant in VARIANTS}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--model", choices=MODELS)
    parser.add_argument("--port", type=int)
    args = parser.parse_args()
    cases = json.loads((HERE / "cases.json").read_text())["cases"]
    prompts = json.loads((HERE / "prompts.json").read_text())
    requests = list(prepare(cases, prompts))
    if args.model:
        if not args.port:
            parser.error("collection needs --port")
        collect(args.model, args.port, args.directory / f"{args.model}.jsonl", requests)
        return
    models = {model: score(model, args.directory / f"{model}.jsonl", requests) for model in MODELS}
    print(json.dumps({"boundary_variant_passes_on_both": all(model["boundaries"]["passes_gate"]
                                                             for model in models.values()),
                      "models": models}, indent=2))


if __name__ == "__main__":
    main()
