# Evidence-packet handoff

This skill produces Central Asia and Caspian regional reasoning. [Agenda Intelligence MD](https://github.com/vassiliylakhonin/agenda-intelligence-md) is primarily a deterministic evidence-packet linter for claim-backed AI output.

The handoff seam keeps claims explicit and gives Agenda Intelligence MD the
source material in one of two forms:

1. Produce the specialist memo with an explicit evidence mode.
2. Select externally checkable factual and quantitative claims. Keep scenarios, assumptions, `[inference]`, and `[analyst-judgment]` statements in the memo rather than presenting them as sourced facts.
3. Give every selected claim a stable `claim_id` and declare the `source_ids` it relies on.
4. Choose the input path:
   - for local source files, create a review manifest whose `sources[]` entries point to paths relative to the manifest;
   - for the inline JSON packet, copy caller-supplied source text into `sources[]`. A URL, list ID, or citation alone is not source text.
5. Add `quotes[]` only for verbatim spans present in the named source.
6. Run the packet through Agenda Intelligence MD before human review.

If a factual claim has no supplied support, keep it in the packet with an empty `source_ids` array. Do not invent sanctions-list text, registry data, or corridor evidence to make the packet pass.

## Install the pinned release

```bash
pip install "agenda-intelligence-md==1.6.0"
```

For PDF input through the local-file workflow, install the optional document
support instead:

```bash
pip install "agenda-intelligence-md[documents]==1.6.0"
```

## Inline JSON packet

The example is intentionally synthetic and describes no real corridor or operator:

```bash
agenda-intelligence check examples/evidence-packet-handoff.json --strict
```

Example: [`examples/evidence-packet-handoff.json`](../examples/evidence-packet-handoff.json).

## Local-file review

Agenda Intelligence MD 1.6.0 can load caller-selected UTF-8 text, Markdown,
DOCX, and optional PDF files without copying their full contents into JSON.
Claims remain explicit; each source entry supplies a `source_id` and a local
`path` relative to the manifest:

```bash
agenda-intelligence review /path/to/manifest.json --out review.md --strict
agenda-intelligence review /path/to/manifest.json --format json
```

The command runs locally, makes no model or network call, and does not repeat
source text in its result. It does not extract claims from free prose. See the
versioned [local evidence review contract](https://github.com/vassiliylakhonin/agenda-intelligence-md/blob/v1.6.0/docs/evidence-review.md)
and [manifest example](https://github.com/vassiliylakhonin/agenda-intelligence-md/blob/v1.6.0/examples/evidence-review/manifest.json).

The local-file adapter is not exposed by Agenda Intelligence MD's Cloudflare
Workers deployment because a Worker cannot read caller-local file paths. Use
the inline evidence-packet contract for remote integrations.

## Interface limits

Both input paths run the same deterministic linter. It checks references,
declared quotes, lexical support, polarity mismatches, and unmatched numbers.
It reports packet completeness, not factual truth, sanctions status, beneficial
ownership, legal sufficiency, or whether the regional judgment is sound. Human
review remains required.

Decision record: [`docs/adr/0003-use-evidence-packet-handoff-as-primary-agenda-seam.md`](adr/0003-use-evidence-packet-handoff-as-primary-agenda-seam.md).

## Preserve reviewed decision-sensitive passages

`python3 scripts/validate_reviewed_memo.py` (also run by repository CI) checks
three explicitly marked passages of the worked Middle Corridor memo against
its [review receipt](../examples/reviewed-middle-corridor-claims.json). The
receipt pairs the exact reviewed wording with a source locator and excerpt;
the source classifies €18.5 billion as estimated infrastructure needs, not
a funding commitment. A change, removal or relocation of these passages
requires a fresh source review and a reviewed receipt update. Do not change
the receipt just to make CI pass: read the source and show both changes to
the reviewer.

This is a text-drift check, not an entailment test. It does not read the
remote source, prove the extract or classification, protect unmarked text,
or validate new memos automatically. Use the evidence-packet handoff and a
source reviewer for assertions outside these marked passages.

The same check records exact text for the named decision sections, not just
individual cited passages. An added assertion, a deleted caveat or a new
heading that splits a decision section holds CI for renewed evidence review.
Re-check material claims against the actual source or policy before updating
the recorded SHA-256. Compare the text diff in review; the digest is not a
signature or a factual verdict. Other sections and documents remain unreviewed
by this check unless explicitly registered.
