# CIM/SMGS handoff QA: multi-line comparison v2

Evidence modes: illustrative source packet (27 synthetic comparisons); live-source-backed historical reference (one public XML file). The comparison records are synthetic, already normalized JSON extracts. No access to KTZ or TRACECA systems, no live XML/EDI validation, and no claims about transport compliance, production accuracy, or savings.

## What the public XML shows

[UN Annex 9](https://unttc.org/documents/reconciling-standardized-dataset-international-standards-and-data-models-development) provides a historical CIM/SMGS XML example. The inspection reads the consignment number and consignee directly. The goods-line `GrossMass` element is blank. A different `Weight` field has a value, but the inspector does not substitute it. The source does not confirm a stable goods-line matching key. The output is marked REVIEW and is deliberately not passed to the comparer.

Download the [original Annex 9 XML](https://unttc.org/sites/unttc/files/2022-10/Annex%209.%20CIM-SMGS.XML_.txt) as `Annex9.xml` to repeat the inspection. The public file is not bundled; its hash and observed output are in [reference-result.json](reference-result.json). A local schema hint in the XML was not resolved or used for validation. The file is not an operator test pair or proof of conformance with D25A.

```sh
python3 inspect_annex.py Annex9.xml
python3 -m unittest -v test_reference.py
```

## What the synthetic comparison adds

- Match goods lines by a stable text identifier, not row position. Flag missing/extra items, duplicates and missing keys. **Never guess** how to match when keys are ambiguous; in that case the whole handoff requires review.
- Keep identification numbers as text, compare consignee separately, and distinguish goods-line gross mass from shipment mass and equipment weight. Compare like quantities exactly in kilograms. KGM and TNE are accepted in these *normalized fixtures*; neither the KTZ interface nor the D25A schema has been tested for TNE.
- Include the exact line key and before/after values in a machine-readable report. A missing or invalid field gives REVIEW, not CLEAR. An unknown or missing mass scope is never inferred.

## Reproduce

Python 3, no dependencies:

```sh
python3 evaluate.py
python3 -m unittest -v test.py
python3 check.py example.json
```

CI reruns the synthetic comparison, checks its output against `results.txt`, and runs `test.py` without downloading the external Annex file.

The last command intentionally returns exit status 1 with two findings; see example-result.json. Use a JSON object with `before` and `after`: each record is an object with text `document_id`, text `consignee`, and non-empty `lines`; each line has a stable text `line_id` and `mass` object with unsigned decimal text `value`, `unit`, and explicit `scope`. Duplicate original JSON keys are rejected. Coordinate the extraction and stable line key with the operator rather than using a guessed composite key or mutable display order.

## What the numbers mean

The labels for 27 synthetic cases were written before running the comparison; see fixture-sha256.txt. This is neither a random sample nor an independent blind evaluation. The original v1 function is preserved; all 10 original tests still pass. On the new cases use that function on the first original row of each record for the single-row baseline. The stronger positional baseline also checks line counts and applies that function to each pair in order. Both baselines and v2 see the same records. The case-level benchmark scores CLEAR/REVIEW; v2 also must match every expected finding label. The original single-row baseline got 12/27 correct, the positional all-row baseline got 22/27, and the stable-key comparison got 27/27. Counts and exact cases are in [results.txt](results.txt). Separate property-style tests verify 36 source/output order combinations, 54 changes across positions/orders/values, six removals and one ambiguous example.

SOURCES.md documents the original paper/EDI field crosswalk. It is a mapping reference, not a claim that the operator implements that profile. The operator's exact unit rule, required fields, valid change exceptions and stable line identifiers are not yet documented here.

## Stop/go

Stop polishing on synthetic data. First get an authorized anonymized before/after pair from a data owner and confirm the exact profile and a stable pre/post matching key. Demonstrate a matched line with source evidence; otherwise stop rather than invent mapping rules. Then blind-review 10–20 representative pairs against the operator's current QA and log misses, false alerts and end-to-end effort. Require zero missed high-priority seeded errors and rule out a material increase in false alerts before calling it pilot-ready. No operator data or live access were used.
