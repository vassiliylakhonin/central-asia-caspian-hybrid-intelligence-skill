# Final judge calibration screen

The revised Gemma judge passed **10 of 16 checks**. The existing 16/16
screen failed. The six-case prose pilot remains unscored by a qualified
method, so substantive regional lift remains undetermined.

## Results

| Check | Archived baseline | Revised judge |
|---|---:|---:|
| Applicability | 3/4 | 4/4 |
| Positive evidence | 6/6 | 6/6 |
| Negative evidence | 0/6 | 0/6 |
| Total | 9/16 | 10/16 |

The revised judge correctly identified an approval question as a question,
which fixed the baseline's sole applicability error. On the negative
evidence cases it again selected lines that lacked the relevant authority,
claim qualification, specific artifact, causal mechanism or plausible false
positive. All 16 replies had a valid response shape. The failures were in
the meaning of the selected evidence.

## Scope and replay

The [protocol](PROTOCOL.md) and [replay script](replay.py) were committed
at `9d6593c` before collection. The [frozen checks](../judge-calibration/checks.json)
and the [archived baseline](../judge-calibration/report.json) come from the
earlier single-item diagnostic. The revised prompt was designed with its
error categories in view. It asks for a short reason before selecting an
answer line, and it uses a larger response budget. The two runs screen
the combined method change on the same synthetic fixtures.

The revised run used the local Gemma 3 4B IT Q4_K_M file with SHA-256
`882e8d2db44dc554fb0ea5077cb7e4bc49e7342a1f0da57901c0802ea21a0863`
and llama.cpp `1 (ac4cdde)` on Darwin arm64. The localhost server used a
4,096-token context, one slot and disabled context shifting. One request
per check used the archived transport with temperature zero and seed
20261206. The request budget was 160 output tokens. The [replies](responses.jsonl)
retain each prompt digest and the full structured reply. The
[report](report.json) retains each expected and observed decision.

Replay the recorded replies from the repository root. The repository
validator checks that the replay reproduces the archived report.

```sh
python3 evals/specialist-lift/grading-gate/replay.py \
  evals/specialist-lift/grading-gate/responses.jsonl
```
