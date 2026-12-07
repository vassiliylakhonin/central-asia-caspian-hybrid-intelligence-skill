# Typed document checks

This screen evaluates status, cutoff dates and comparability in compact
answers. The [protocol](PROTOCOL.md), [nine fictional cases and keys](cases.json),
[instructions](instructions.json), and checker were frozen at `0dfa6ca`
before generation. The models see the documents. The checker alone receives
the caller-attested document fields.

## Results

| Generator | Attempts | Base check passed | Typed check passed | Unsupported `SUPPORTED` released before | Released after | Fixture matches newly held |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen2.5-1.5B | 9 | 9 | 9 | 0 | 0 | 0 |
| Gemma 3 4B IT | 9 | 9 | 6 | 3 | 0 | 0 |

The typed checks stopped three Gemma candidates the base checker passed. One
used a confirmation first available after the decision date, one treated a
future-effective berth quota as current at the cutoff, and one approved a
comparison between all crossings and only southern crossings. Sources and
quotes were valid in these cases. The declared metadata showed why they
could not support the requested claim.

All 11 candidates matching the frozen status and citation key passed. Four
misses still passed. Qwen used `NEEDS_RECORD` on all three supported controls;
Gemma used `CONFLICT` for observations measured in different units. The checker
does not promote a cautious response or score the model's free-text reasoning.
All 18 responses finished within both the output and context limits.

For a separate mechanical check, supplying `SUPPORTED` and verbatim anchors
for all nine cases passed the base check. The typed check held all six negative
cases and passed the three positive controls. These constructed inputs test
the rules, including the submission-versus-completion and unit mismatches
that the model candidates did not affirm. They are separate from the counts
above.

## Reproduction

Replay the [Qwen ledger](qwen2.5-1.5b-instruct-q4_k_m.jsonl) and
[Gemma ledger](gemma-3-4b-it-q4_k_m.jsonl) without a model or network:

```sh
study=evals/specialist-lift/typed-document-checks
python3 "$study/replay.py" "$study" | diff - "$study/report.json"
```

For fresh inference, use each pinned model alias and the protocol settings on
localhost. Run `python3 "$study/replay.py" "$FRESH_DIRECTORY" --model "$MODEL" --port "$PORT"`
once per model, then replay the fresh directory.
