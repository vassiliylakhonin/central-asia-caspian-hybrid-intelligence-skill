# Routed regional context screen

This screen uses 10 regional cases and two controls. Qwen and Gemma each select
a mechanism and a verification artifact in separate calls. A has the scenario
and options. B adds compact GTTA. C adds one regional card selected by the case
topic. See the [protocol](PROTOCOL.md), [fixtures](cases.json) and [cards](cards.json)
frozen in `6cda75d` before inference.

Each result reports mechanism points and evidence points separately. The
pre-set gate requires C to beat B in combined regional points on both models,
with no loss in regional evidence points or combined points on either control.

## Results

| Model | Condition | Mechanism /10 | Evidence /10 | Total /20 | Controls /4 |
| --- | --- | ---: | ---: | ---: | ---: |
| Qwen2.5-1.5B | A | 6 | 10 | 16 | 4 |
| Qwen2.5-1.5B | B | 4 | 10 | 14 | 4 |
| Qwen2.5-1.5B | C | 6 | 10 | 16 | 4 |
| Gemma 3 4B IT | A | 6 | 10 | 16 | 4 |
| Gemma 3 4B IT | B | 7 | 10 | 17 | 4 |
| Gemma 3 4B IT | C | 9 | 10 | 19 | 4 |

C met the fixed gate on both models. Both recovered the directional-demand
mechanism. Qwen also recovered the shared payment-rail dependency, while Gemma
recovered the distinction between operating staff and current ownership control.
Both models missed the ferry cycle-time mechanism in every condition. Qwen's
routed total equalled its scenario-only score.

All 144 requests ended normally and fit the context. The compact GTTA condition
used 298–324 input tokens across the two models. The routed condition used
439–782. Evidence choices scored at ceiling in every arm, so this set measures
no improvement in choosing verification artifacts. The fixture provided the
topic and the answer options. The experiment does not test automatic topic
routing, open-ended memos, or a length-matched context control. The
[compact regional mode](../../../docs/compact-regional-mode.md) applies the
pattern as an option for narrow requests.

An integration smoke test with Gemma exposed two prompt issues. Sending the
entire skill in the answer-generation context led it to rewrite instructions or
ask for the already supplied scenario. With the compact instructions and the
single maritime card it identified the cycle-time mechanism and diagnostic port
records, but mislabeled fictional facts as user-provided sources. The mode
documents a separate compact handoff and tells the caller to include the known
evidence mode. With that setup, Gemma preserved `illustrative source packet` and
provided a mechanism and diagnostic records on two fictional requests, one
maritime and one involving USD settlement. These were integration spot checks.

## Reproduction

From the repository root, replay both model ledgers and compare the result:

```sh
study=evals/specialist-lift/routed-context
python3 "$study/score.py" "$study" | diff - "$study/report.json"
```

The [Qwen ledger](qwen2.5-1.5b-instruct-q4_k_m.jsonl),
[Gemma ledger](gemma-3-4b-it-q4_k_m.jsonl) and [report](report.json) retain all
conditions. To repeat inference, start the checkpoint for the alias on
localhost with the settings in the protocol, then run
`python3 "$study/score.py" "$FRESH_DIRECTORY" --model "$MODEL" --port "$PORT"`
for each model. Select a new directory for the fresh ledgers.
