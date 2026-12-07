# Structured regional transfer screen

The [judge calibration](../judge-calibration/README.md) showed that the local
Gemma judge accepts unsupported evidence. This screen uses exact answer keys
to test a narrower task on six new fictional scenarios. Each question asks
the model to choose one mechanism and one verification artifact from three
options. The [scenarios and answers](cases.json) were frozen in `e69b382`
before generation. The keys are excluded from all requests.

- A receives the scenario and answer choices.
- B adds the [frozen GTTA skill](../runs/2026-12-06-local/inputs/horizontal.md).
- C adds the same [short set of regional excerpts](regional.md) to B on every
  case. The excerpts come from the regional repository at `9911bb25`.

The experiment uses Qwen2.5-1.5B-Instruct Q4_K_M in one local slot with the
[first pilot's checkpoint, seed and temperature](../runs/2026-12-06-local/PROTOCOL.md).
Each condition gets an 80-token allowance with structured decoding and a
16,384-token context. There are no tools or retries. Incomplete and malformed
outputs score zero. The generic accounts-payable control is reported separately.
The test measures recognition from supplied choices. It does not test open-ended
reasoning, factual verification, or the full regional package.

## Observed result

| Scenario | A | B | C |
| --- | ---: | ---: | ---: |
| Caspian water level and vessel payload | 1/2 | 0/2 | 1/2 |
| Directional rail interface | 1/2 | 1/2 | 1/2 |
| Corporate registry and control | 2/2 | 2/2 | 1/2 |
| Mirror statistics classification break | 2/2 | 1/2 | 1/2 |
| Financing leverage | 2/2 | 2/2 | 2/2 |
| **Regional total** | **8/10** | **6/10** | **6/10** |
| Accounts-payable control | 2/2 | 2/2 | 2/2 |

All 18 requests returned valid choices and fit the context. Relative to B,
C gained one correct mechanism overall (2 to 3 of 5) and lost one verification
artifact (4 to 3 of 5). It identified the rail interface and the classification
break where B missed them. It missed the ownership mechanism that B found.
The regional excerpts changed individual choices without improving the total.

This was one frozen set with five regional cases and one small local model.
Choices and a shared regional excerpt set constrain the task. The tie is a
result for this configuration and provides no equivalence claim about the
skills. The [blind prose pilot](../runs/2026-12-06-local/README.md) remains
inconclusive because its judge failed evidence checks.

## Reproduction

Recompute from the [raw replies](responses.jsonl) and compare with the
[stored report](report.json) without a model:

```sh
cd evals/specialist-lift/structured-transfer
python3 score.py responses.jsonl | diff - report.json
```

For fresh inference, start llama.cpp on localhost with the same checkpoint,
context size, alias `qwen2.5-1.5b-instruct-q4_k_m`, a single slot and context
shifting disabled. Then use `python3 score.py fresh-responses.jsonl --port "$PORT"`.
