# Specialist-lift protocol 2

Compare A (no skill), B (GTTA only), and C (GTTA plus the complete regional reference
package). C includes the root, regional logic, risk archetypes, source guide,
currency watch, and analysis contract. All arms receive the same question, source
access (no tools), output budget, temperature, and model. Prompt length is an
explicit treatment difference; report token usage and truncation, and repeat
runs before generalizing. A equal to B does not invalidate C minus B: regional
coverage may be insensitive to the horizontal method.

The rubric is model-drafted from committed regional references and requires
author review. Coverage scoring is not factual accuracy or practitioner validation.
The [first local pilot](runs/2026-12-06-local/README.md) retains the full scoring
record and documents judge failures. Treat its totals as diagnostics.
The [standalone calibration](judge-calibration/README.md) and
[structured transfer screen](structured-transfer/README.md) track the follow-up.
The [routed context screen](routed-context/README.md) compares compact GTTA with
topic-specific regional references on two local models.
The [automatic routing screen](route-selection/README.md) removes the supplied
topic and tests compact, full-workflow and generic routes.
The [compact evidence screen](compact-evidence/README.md) supplies the topic
and measures status, citations and document requests in open responses.
The [compact packet check comparison](compact-packet-check/README.md) measures
which documented fixture misses reach release after a mechanical check.
The [typed document checks comparison](typed-document-checks/README.md) measures
the effect of caller-attested status, date and measurement fields on release.
The [document-first replay](document-first/README.md) compares resolving those
fields before generation with checking the candidate after generation.

## Prepare and freeze

Choose the actual generator and a judge from a different vendor family before
preparation. Supply exact identifiers rather than treating example names as runs.

```bash
python evals/specialist-lift/tools/lift_eval.py prepare NEW_RUN_ID \
  --model GENERATOR_ID --model-family openai \
  --judge-model JUDGE_ID --judge-family anthropic \
  --horizontal-skill ../global-think-tank-analyst/SKILL.md \
  --output-budget 4096 --temperature 0 --seed 20260930
```

Commit `manifest.json`, `inputs/`, `prompts/`, and the separate `blinding-key.json`
before generation. The manifest pins complete source files, cases (including
context), rubric items and prompts. Use fresh contexts, the declared settings,
and no browsing in all arms. Save all three outputs per case under
`runs/NEW_RUN_ID/outputs/CASE_ID__condition_A.md` (and B/C). Retain provider logs,
settings actually used, token counts, truncation and retry records. The harness
checks saved bytes, not whether the provider followed those settings.

## Export blind packets

```bash
python evals/specialist-lift/tools/lift_eval.py judge NEW_RUN_ID
```

Commit the output receipts before judging. Send **only `judge/`** to the judge;
keep the manifest, model identities, and blinding key outside its context. Text
style may reveal an arm despite label removal; disclose that limitation. Export
refuses missing or empty outputs and freezes their hashes. Each packet contains
the frozen question and decision context seen by all three conditions, alongside
the anonymous outputs and rubric. Use the question and decision context to judge
item applicability across all three answers. Keep control labels and case design
notes outside the judge's context.

Write `scores.json` with every case, anonymous output and rubric item:

```json
{"cases":{"CASE_ID":{"output_1":{"S1":{"satisfied":true,"rationale":"Criterion matches this mechanism","evidence":"verbatim span from this output"}}}}}
```

This excerpt is a shape example, not a complete accepted score file. Include
`output_1`, `output_2`, `output_3` and every S item. Use `false` for unmet criteria;
use `null` only when the criterion is inapplicable to the question, consistently
across all three outputs. Every item needs a rationale; positive items need a
verbatim span. Numeric totals, including out-of-range scores, are rejected.

```bash
python evals/specialist-lift/tools/lift_eval.py score NEW_RUN_ID
python evals/specialist-lift/tools/validate_lift.py
```

The report calculates item totals, applicable denominators, raw and normalized
C-minus-B differences. Scoring and report validation also reconstruct the judge
packets from the frozen case snapshots, rubric, and outputs and require them to
match the exported packets. An older export lacking question and decision
context needs a fresh run before scoring.
Read controls before measured cases and publish null/negative results. A small
null result does not establish equivalence or justify retiring a skill; distinguish
underpowered measurement, loading defects, and substantive redundancy.

## Historical preparations

Protocol-1 preparations are retained unchanged for the audit trail. They cannot
be scored under protocol 2: prepare a new run with complete references and receipts.
No historical holdout or published model output is rewritten.
