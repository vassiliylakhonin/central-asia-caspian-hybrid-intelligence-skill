# Single-item judge calibration

This diagnostic tests a focused Gemma judge on new, synthetic examples with
fixed answers. It isolates the applicability and evidence errors in the
[first specialist-lift pilot](../runs/2026-12-06-local/README.md). It uses
neither the original six scenario prompts nor the pilot outputs as test items.

The [16 frozen checks](checks.json) cover four applicability decisions and six
positive/negative evidence pairs. The fixtures use stipulated facts, fictional
authorities and deliberately short answers. A passing evidence decision must
select the exact supporting line. For a negative example it must return
`NONE`. Every expected response is withheld from Gemma.

The acceptance gate is **16/16** for this screening step. A missed applicability
decision, a wrong or absent evidence line, and an invalid output each fail the
gate. The run makes a single request per check without repairs. It uses the same
Gemma checkpoint, temperature and seed as the pilot, a 4,096-token context,
and a 48-token response allowance. A passing screen still needs validation
on full-length answers and transfer tests on a fresh case set.

## Observed result

Gemma passed **9/16** checks. It got 3/4 applicability decisions and 6/12
evidence decisions right. It selected the correct line on all six positive
examples and falsely accepted all six negative examples. It also treated a
user's question about approval as a vendor assertion. The scoped judge fails
the pre-set screen, so the [separate structured study](../structured-transfer/README.md)
uses fixed answer keys and excludes model grading.

The cases and protocol were frozen in `33cb680` before collection. The
[raw replies](responses.jsonl) and [case-by-case report](report.json) preserve
all decisions. Recompute the report locally without a model:

```sh
cd evals/specialist-lift/judge-calibration
python3 calibrate.py responses.jsonl | diff - report.json
```

## Inference replay

To collect a new ledger, start llama.cpp on localhost with the alias
`gemma-3-4b-it-q4_k_m`, the [recorded Gemma checkpoint](../runs/2026-12-06-local/PROTOCOL.md),
one slot, and context shifting disabled. From the repository root:

```sh
python3 evals/specialist-lift/judge-calibration/calibrate.py fresh-responses.jsonl --port "$PORT"
```
