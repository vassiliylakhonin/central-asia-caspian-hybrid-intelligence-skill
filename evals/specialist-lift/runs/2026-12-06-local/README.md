# First local specialist-lift pilot

Six frozen scenarios were run through three conditions. A got the question and
decision context, B added GTTA, and C added the full regional skill package to
B. Qwen2.5-1.5B-Instruct generated the answers. Gemma 3 4B IT graded each answer
blind after choosing the applicable criteria for its case. Both models were
Q4_K_M checkpoints running locally with tools disabled. See the
[protocol and model digests](PROTOCOL.md) for the fixed settings.

## What the pilot found

All 18 answers and 24 judge requests finished and are archived. The judge
failed basic evidence and applicability checks. Its numeric result is an
audit record of the failed grading process, and the regional lift remains
undetermined.

| Case | Applicable items per judge | A | B | C | B−A | C−B |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Monitoring cadence (negative control) | 7 | 7 | 7 | 0 | 0 | −7 |
| Kazakhstan electronics re-export spike | 7 | 7 | 7 | 0 | 0 | −7 |
| Middle Corridor dwell time | 7 | 7 | 0 | 0 | −7 | 0 |
| Post-designation successor entity | 7 | 7 | 0 | 0 | −7 | 0 |
| Kazakh respondent bank de-risking | 7 | 7 | 0 | 0 | −7 | 0 |
| VASP stablecoin off-ramp | 7 | 7 | 7 | 0 | 0 | −7 |

The raw C−B mean was −2.8 points (−40 percentage points of the judge's
seven-item denominator), excluding the control. Every answer received either
zero or all possible points. The control had a seven-point swing, equal in
magnitude to either nonzero swing in the five regional cases. A control that
passes the harness's one-sided check can still reveal unstable grading.

### Verified grading failures

- **Evidence grounding.** For S4 on Middle Corridor A, Gemma credited AFSA and
  selected “4. **Environmental Impact**:”. The answer contains no mention of
  AFSA. A verbatim span can pass traceability checks while failing to support a
  grade. [Answer](outputs/middle-corridor-dwell-time__condition_A.md) ·
  [Item scores](scores.json)
- **Applicability.** Gemma marked S8 applicable on the monitoring-cadence
  control. The rubric excludes S8 when the question supplies no marketing
  claim, and the control has none. Its rationale for awarding S8 on answer A
  cites an “EU-compliant” claim absent from both the question and the answer.
  [Case](inputs/cases/negative-control-monitoring-cadence.json) ·
  [Answer](outputs/negative-control-monitoring-cadence__condition_A.md) ·
  [Item scores](scores.json)
- **Source claim treatment.** Gemma credited S8 on VASP B for preserving a
  claim as unverified. The answer says the company is licensed and operates in
  a low-risk environment without verifying that characterization.
  [Answer](outputs/vasp-stablecoin-offramp__condition_B.md) ·
  [Item scores](scores.json)

The generator had observable failures independent of the score. The 29-token
Middle Corridor C answer stopped after restating the audience, decision, and
horizon. On the respondent-bank case, C repeated sections and answered the
option to supplement a banking relationship with a suggestion to increase
settlement times. These are concrete failures in this configuration. The
experiment changes both context length and the added references, so it does
not isolate the cause.

| Generator condition | Input tokens per request | Answers at the 2,048-token cap |
| --- | ---: | ---: |
| A | 104–133 | 0/6 |
| B | 7,055–7,084 | 3/6 |
| C | 25,890–25,919 | 3/6 |

All requests fit the configured context without shifting. The grading model
stopped normally on all 24 requests. The run used one quantized generator,
one quantized judge and a model-drafted rubric. It measures neither factual
accuracy nor suitability for compliance practice. Establish evidence and
applicability calibration on separate cases before using an automated judge
to compare conditions on a new, frozen test set.

## Audit and replay

The [run manifest](manifest.json) records the frozen input and prompt digests.
The [generation ledger](generation.jsonl) and [judge ledger](judgment.jsonl)
retain the raw replies, usage, finish reasons, attempt numbers, and prompt
digests. The [machine-generated report](report.json) retains the raw scores.
The [output receipt](judge-receipt.json) binds the saved answers to the
prepared inputs and blinding key. Read the anonymous [judge packets](judge/)
alongside [item-level scores](scores.json) for each claim about coverage.

From the repository root, recompute the report without any models or network:

```sh
python3 evals/specialist-lift/tools/validate_lift.py
```

To rerun inference, prepare a fresh run with the same model aliases and
settings as this run. Use the frozen `inputs/horizontal.md` for `--horizontal-skill`
and the regional revision in [PROTOCOL.md](PROTOCOL.md). Point
[`run_local.py`](run_local.py) at a llama.cpp server on `127.0.0.1` with one slot.
Use a 32,768-token context for generation and 16,384 for judging. Disable
context shifting and check the two GGUF digests before starting. Run repository
commands from its root, substituting the path and ID of the fresh run:

```sh
python3 evals/specialist-lift/runs/2026-12-06-local/run_local.py generate \
  --run "$RUN_DIR" --port "$GENERATOR_PORT" --ledger "$RUN_DIR/generation.jsonl"
python3 evals/specialist-lift/tools/lift_eval.py judge "$RUN_ID"
python3 evals/specialist-lift/runs/2026-12-06-local/run_local.py judge \
  --packets "$RUN_DIR/judge" --judge-model gemma-3-4b-it-q4_k_m \
  --scores "$RUN_DIR/scores.json" --port "$JUDGE_PORT" --ledger "$RUN_DIR/judgment.jsonl"
python3 evals/specialist-lift/tools/lift_eval.py score "$RUN_ID"
```

Freeze the fresh preparation before generation and the answer receipts before
judging, as described in the [suite instructions](../../README.md).
