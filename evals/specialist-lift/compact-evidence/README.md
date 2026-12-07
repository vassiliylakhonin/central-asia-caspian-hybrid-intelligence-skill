# Compact answers from source packets

This is an open-response screen for the opt-in compact regional mode. Qwen
and Gemma each answer nine new fictional requests with and without the compact
instructions and one regional reference. No answer choices are offered for
the mechanism or document request. The [requests and keys](cases.json),
[instructions](instructions.json), and [protocol](PROTOCOL.md) were frozen
in `145a275` before collecting answers.

Automated checks cover the packet status, evidence-mode label, verbatim
citations, required spans, and diagnostic terms in the requested document.
The report preserves the prose for inspection. An exact quote shows what a
source says. It does not prove that a generated inference is sound.

## Results

Each column counts cases out of nine. All 36 replies stopped normally and
matched the response shape. None required context shifting.

| Model | Input | Correct status | Exact evidence mode | Verbatim quotes | Required spans | Diagnostic record terms | All checks |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen2.5-1.5B | Packet only | 5 | 9 | 7 | 7 | 2 | 2 |
| Qwen2.5-1.5B | Compact mode | 4 | 9 | 6 | 5 | 0 | 0 |
| Gemma 3 4B IT | Packet only | 7 | 9 | 8 | 7 | 4 | 1 |
| Gemma 3 4B IT | Compact mode | 5 | 8 | 7 | 6 | 0 | 0 |

The compact instructions and targeted reference did not improve the tested
checks. Every compact response missed the required diagnostic record terms.
Several supplied only the ID or text of an existing document as the record
to request. The [per-case report](report.json) preserves the text and each
check, including the status and citation results.

Two examples show where answers became unreliable:

- **Water level and payload.** The packets gave a gauge reading and design
  deadweight, with no approved operating draft or payload allowance. Both
  compact answers assigned `SUPPORTED`. Qwen named a payload constraint but
  gave no supporting link. Gemma explicitly inferred a reduced permissible
  draft from the gauge. The packet supports a question about limits for this
  vessel and route. [Case and locked key](cases.json)
- **Conflicting appointment rights.** The two packet schedules gave different
  exclusive holders for the same date and concession. Gemma's compact answer
  labeled the conflict but requested one of the two disputed schedules as the
  record to settle it. The signed governing instrument would address the gap.
  [Case and response](report.json)

The recorded pass count is a screening result. For example, the packet-only
Qwen answer on returned payments passed the diagnostic term check while naming
`R23`, an invented identifier, in the evidence request. The check validates
source IDs inside the `citations` field and only matches diagnostic terms in the
free-text request. This English-language fictional set and its two small local
models leave prose quality and real-world performance open.

## Reproduction

Replay the [Qwen ledger](qwen2.5-1.5b-instruct-q4_k_m.jsonl) and
[Gemma ledger](gemma-3-4b-it-q4_k_m.jsonl) without model access:

```sh
study=evals/specialist-lift/compact-evidence
python3 "$study/score.py" "$study" | diff - "$study/report.json"
```

For fresh inference, start each local model at the alias and settings in the
[protocol](PROTOCOL.md). Run
`python3 "$study/score.py" "$FRESH_DIRECTORY" --model "$MODEL" --port "$PORT"`
once per model, then replay the new directory.
