# Compact packet release check

Compare the same structured candidates before and after the
[packet check](../../../scripts/check_compact_packet.py). The
[protocol](PROTOCOL.md), [eight new packets and keys](cases.json),
[generation instructions](instructions.json), and checker were frozen in
`79e26f5` before collecting output from the two local models.

The fixture key checks the packet status, required verbatim spans, and target
terms from the record request. The checker sees the candidate, trusted sources,
and the caller's declared conflict pairs. It does not see the fixture key or
use a model. A passed key miss is a candidate that the checker forwards even
though it missed at least one of the three fixture criteria.

## Results

| Model | Candidates | Raw key misses | Key misses held | Key misses passed | Key matches held |
| --- | ---: | ---: | ---: | ---: | ---: |
| Qwen2.5-1.5B | 8 | 8 | 4 | 4 | 0 |
| Gemma 3 4B IT | 8 | 5 | 3 | 2 | 3 |

The first replay held 7 of 13 key misses. For example, the case about a pending
ownership transfer contained only a June register extract. Qwen proposed the
same record and scope, so the checker held the response. It also held both
declared conflict cases for Qwen, which labeled them `NEEDS_RECORD` even after
citing both sides. The unmarked voting-rights conflict passed after Qwen
labeled it `SUPPORTED` and cited both authentic records. One Qwen response
reached the output cap and was held as incomplete. No request exceeded context.

### Replay with the packet's evidence-mode label

The primary result used the model's label as received. Gemma supplied the
wrong evidence-mode label in six responses. Three matched the fixture key and
three missed it. In a separate replay, the caller supplied the trusted label
without changing any generated content or fixture results. With that setup,
the check held 4 of 13 key misses and passed 9 of them across both models. It
passed all three fixture matches. For example, it still passed a Gemma answer
that inferred completed control transfer from a pending application.

The check reduces some errors involving record identity, incomplete output and
declared conflicts. A passing answer can still misuse a valid quote, omit a
needed document, or overlook a conflict the caller has not marked. These
counts describe the tested packets and checkpoints.

## Reproduction

Replay offline from the repository root:

```sh
study=evals/specialist-lift/compact-packet-check
python3 "$study/score.py" "$study" | diff - "$study/report.json"
```

The [Qwen ledger](qwen2.5-1.5b-instruct-q4_k_m.jsonl),
[Gemma ledger](gemma-3-4b-it-q4_k_m.jsonl), and [report](report.json) retain
all responses and both replays. Use the published revision for the same checker
behavior. To regenerate, start the model server with the protocol
settings and run `python3 "$study/score.py" "$FRESH_DIRECTORY" --model "$MODEL" --port "$PORT"`
for each model, then replay the fresh directory.
