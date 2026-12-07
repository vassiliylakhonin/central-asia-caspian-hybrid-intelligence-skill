# Automatic regional route selection

The experiment asks each model to route 24 requests without a supplied topic.
There are eight compact, eight full-workflow, and eight generic cases. An
exact compact answer must choose the right reference group. See the
[protocol](PROTOCOL.md), [requests and expected routes](cases.json), and
[prompt variants](prompts.json) frozen in `ec3384a` before generation.

## Results

| Model | Prompt | Exact route /24 | Compact reference /8 | Full /8 | Generic /8 |
| --- | --- | ---: | ---: | ---: | ---: |
| Qwen2.5-1.5B | Catalog | 5 | 3 | 0 | 2 |
| Qwen2.5-1.5B | With precedence rules | 8 | 2 | 1 | 5 |
| Gemma 3 4B IT | Catalog | 8 | 5 | 1 | 2 |
| Gemma 3 4B IT | With precedence rules | 9 | 6 | 2 | 1 |

**Both models failed the fixed gate.** The prompt with precedence rules sent
seven of Qwen's eight full-workflow cases and six of Gemma's to compact
references. Both sent requests for current sailing capacity, current company
ownership and a live bank onboarding decision to compact analysis. Both also
routed generic prompts containing regional terms to regional references. The
precedence rules improved exact totals, with different effects by mode.

Under the precedence prompt, Qwen got 4/12 English and 4/12 Russian routes
exactly right. Gemma got 5/12 English and 4/12 Russian routes right. This small
sample does not support conclusions about language-specific performance.
All 96 calls stopped normally and returned a catalog route. Inputs fit the
context without shifting.

Keep the caller's explicit choice for compact mode. This experiment classified
requests only. It did not load a reference, verify an actual decision, or generate
the requested prose. The [case report](report.json) retains every choice.

## Reproduction

The [Qwen replies](qwen2.5-1.5b-instruct-q4_k_m.jsonl),
[Gemma replies](gemma-3-4b-it-q4_k_m.jsonl), and [case report](report.json)
preserve both prompts' outcomes. To replay offline from the repository root:

```sh
study=evals/specialist-lift/route-selection
python3 "$study/score.py" "$study" | diff - "$study/report.json"
```

For fresh inference, start each pinned model on localhost with the alias and
settings in the protocol. Run
`python3 "$study/score.py" "$FRESH_DIRECTORY" --model "$MODEL" --port "$PORT"`
once per model into a fresh directory, then replay that directory.
