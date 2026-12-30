# Changelog

All notable changes to this repository are documented here.

## Unreleased

- Optional trade quote charge coverage with caller-declared evidence references
  or not-applicable rationale. Missing or excluded required charge categories
  withhold totals, even when recorded extras are zero; legacy default outputs
  remain unchanged. Synthetic examples only.

- eCMR handoff: compare gross weight by confirmed goods-line `GlobalID` so that
  swapping two IDs is detected even when positional totals do not change (#84).
- eCMR handoff: retain confirmed package reassignments alongside incomplete
  evidence. Ambiguous links stay unconfirmed; a partial export does not
  establish that cargo was lost (#85).
- These checks were verified on synthetic fixtures, not on production exports.

## 1.0.1 (2026-12-09)

- Pin source-reviewed EBRD funding claims and require re-review when the claims change. Separate estimated infrastructure needs from committed financing; reject incompatible capacity units and compare constraints before rounding.

- Reject incompatible units, unknown fields, and invalid numeric values in
  Caspian capacity scenarios. Determine the binding constraint before rounding.
- Correct Middle Corridor example sourcing. Separate historical traffic,
  conditional projections, investment needs and actual bookable capacity.

- Added `--decide` for compact packets with trusted document fields. It returns
  a status, source references and a verification request before generation.
  Added an offline comparison using ten scripted packets and saved model replies.
- Added optional caller-attested document checks for dated statuses and
  comparable measures. On the frozen nine-packet test, the addition stopped
  three unsupported confirmations that passed the base packet check.
- Added a local check for compact responses to supplied source packets, with
  verbatim citations, declared conflicts, structured record requests, and
  verification instructions for held responses. Archived the new eight-packet
  evaluation and evidence-mode replay.
- Archived an open-response screen using fictional source packets with enough,
  missing, or conflicting evidence. The compact arm passed all recorded checks
  on zero of nine cases for both local models.
- Archived a 24-request bilingual comparison of automatic route selection on
  two models. Both failed the acceptance gate, especially on requests needing
  the full workflow. The compact mode remains caller-selected.
- Added an optional compact regional mode for a single mechanism and evidence
  request. A frozen two-model screen found two additional correct mechanism
  selections per model over compact GTTA. Evidence and control choices were
  correct in every condition.
- Added an offline-replayable calibration of the focused Gemma judge and a
  separate structured screening experiment on six new fictional cases. Gemma
  failed the calibration gate. Regional excerpts tied GTTA on the fixed-key
  screen, at 6/10 across the five regional cases.
- Archived the first local specialist-lift pilot with 18 generated answers,
  blind judge replies, item scores, and a replayable report. The pilot found
  grounding and applicability failures in the judge. Lift remains undetermined.
- Specialist-lift judging packets now include the frozen question and decision
  context. Scoring checks the exported packets against the saved inputs and
  answers. No model results were added.
- Freshness pass 2026-12-05: `docs/currency-watch.md` catalogue re-dated and five previously never-checked topics (OFAC Russia-related, UK list source, Kazakhstan AML rules, CPC, Trans-Caspian gas) partly re-checked, each entry stating exactly what was and was not checked; the other unverified topics stay unverified. Seven May-2026 examples got a "past its source-guide horizons, not re-verified" notice. No example content was rewritten or re-dated.
- Added `examples/corridor-quote-check-01/`: a manual "corridor quote and document check" template (16 quote fields, document-trail checklist from the World Bank 2026 TCTC report, carrier questions, comparison sources) and a worked example on the public TITR 2026 tariff tables (ferry and both Baku feeder tables, opened and read), including the ten gaps that run found in the first draft. Hypothesis and rehearsal only (`INTERNAL_TECHNICAL_ONLY`, `marketEvidence: NONE`): no quote parser, no demand test, no live quote, document list not confirmed with a forwarder.
- Added `examples/wb-tctc-evidence-review-01/`: a public-source evidence
  review of 14 material claims in the World Bank Group Trans-Caspian
  Transport Corridor report (Sep 2026), as a worked example of the
  shared-evidence-table practice applied to a live high-authority corridor
  publication. Result: 1 confirmed against an independent primary source,
  0 fabricated, 4 consistent only with the same publisher, 4 partial,
  3 conflicting across measurement definitions, 1 not publicly verifiable.
  Internal technical rehearsal evidence only (`INTERNAL_TECHNICAL_ONLY`,
  `marketEvidence: NONE`), same honesty labels as `cku-public-shadow-01`.
- Extended `audit_trade_packet` from a single list of consistency checks to
  per-field verdicts over the critical fields (HS codes, amount, currency,
  dates, named parties, Incoterms), with a worst-of aggregate: one failed
  field fails the packet no matter how the others look, and a field with too
  little data to compare is marked `needs_human_review` instead of passing.
  Documents may now carry an optional `amount`, `currency`, `seller` and
  `buyer`. Existing `checks` and `flags` output is unchanged. This
  non-compensatory, human-routing shape follows the evaluation argument of
  arXiv:2611.02775 - a single methodological preprint (the author claims no
  empirical result) written for financial document recognition, applied here
  by analogy to trade packets.
- Added AIS/GNSS-spoofing indicators to the sanctions-evasion-relevant
  archetypes (re-export / transshipment, energy / logistics chokepoint) and
  a currency-watch topic on spoofing as a leading indicator. Method basis:
  arXiv:2609.37676, the first large-scale measurement of maritime GPS
  spoofing (AIS data, late 2024 to early 2025); a single preprint, and its
  detection pipeline needs global AIS data this skill does not hold, so the
  addition is a watch indicator, not a detection capability.

- Added a third implemented MCP tool, `audit_trade_packet`: deterministic
  consistency checks over caller-supplied trade-document fields. Compares
  normalized HS-code sets across contract/invoice/bill of lading (including
  same-heading different-subdivision splits), date ordering (contract <=
  invoice <= bill of lading; certificate of origin <= bill of lading), and
  freight/insurance payers against the Incoterm allocation per ICC Incoterms
  2020 definitions. No external data, no price assessment, no authenticity
  judgment; a flag means the supplied fields disagree, and a consistent
  result is not a clearance.
- Added a second implemented MCP tool, `draft_field_dd_checklist`: a fixed template
  of documents to request and questions to ask local counsel in Central Asia /
  Caspian when open-source data is insufficient. Every item is marked
  `verify_with_local_counsel`; the tool holds no jurisdiction data, screens
  nothing, and returns no verdict. A blank country is rejected without a
  default.
- Added an optional per-group `draft_constraint` to `estimate_caspian_capacity`:
  caller-supplied available depth, underkeel clearance, design draft and a
  specialist tonnes-per-metre figure (each with a stated source) reduce the
  group's payload by the draft shortfall, capped at the full payload. The tool
  holds no Caspian sea-level or port-depth data; the linear reduction is the
  caller's approximation, not a specialist payload assessment.
- Added the first implemented MCP tool, `estimate_caspian_capacity`: deterministic
  Caspian capacity estimation over caller-supplied figures. Each figure enters as
  a low/high range with a required caller-stated source; source-less or inverted
  figures are rejected, never defaulted. The tool returns per-group and fleet
  capacity ranges, usable throughput against supplied interface constraints, the
  binding constraint (which can differ between low and high), and the arithmetic
  assumptions. It holds no regional data, does not infer draft from water levels,
  does not model demand, and expresses no likelihood; output is marked
  `result_is_not_a_finding` with `human_review_required`. The three screening
  tools remain `not_implemented`. Package version bumped 0.2.0 → 0.3.0.
- Published shadow case `cku-public-shadow-01` under `examples/cku-public-shadow-01/`: a DRAFT public-source bankability screen of the China–Kyrgyzstan–Uzbekistan railway JV financing, produced with the corridor-bankability-analyst toolkit (separate private repo) under its public shadow test contract v1.0 (`PROSPECTIVE_BLIND`, 9 frozen public model sources, 3 sealed holdouts, internal-agent review). Published verbatim with its claim ledger (28 claims: 20 supported, 0 fabricated, 8 conflicting and carried as explicit gaps), review notes and harness report (`evidenceClass: INTERNAL_TECHNICAL_ONLY`, `marketEvidence: NONE`). This is rehearsal evidence, not market validation; it changes no Bar status, no evidence-mode counts and no flagship-example claims.
- Added a GTTA composition rule. `SKILL.md` gains a `Composition with the Horizontal Method (GTTA)` section and `docs/analysis-contract.md` expands its composition note into a shared confidence vocabulary (`Low` / `Moderate` / `High`; this repo's earlier `medium` spelling is GTTA's `Moderate`). When both skills are loaded, GTTA's memo mode and canonical output labels govern the memo structure, while this skill's mechanisms, archetypes, evidence requirements and confidence ceilings apply unchanged and narrow, never raise, the confidence level. The Confidence Footer scale is renamed to the shared labels with unchanged criteria and hard rules. Documentation-only alignment; no mode, schema, eval or benchmark change. This is Bar 2 content, not Bar 3 progress.
- Added archetype 17, **Cyber / digital-hybrid exposure**, to `docs/risk-archetypes.md` (mechanism, indicators, evidence needed, false positives, watch-next triggers, role-based mitigation questions, hard stops and confidence ceilings, anti-criteria, concrete examples, source-class row). Cyber is framed as a transmission channel into sanctions, AML, corridor and data-localisation exposure, linked to archetypes 5 and 12-14, not as a sector label. Added a scope entry in `docs/regional-logic.md`, a cyber source class and a 3-month freshness horizon in `docs/source-guide.md`, and a new `docs/currency-watch.md` topic (partly verified 2026-11-09; original legal texts and national CERT sources were not retrieved).
- Added a `live-source-backed` example, `examples/live-source-backed-cyber-digital-hybrid.md` (retrieval date 2026-11-09), with vendor threat reports, secondary reporting and explicit limits. Evidence-mode counts updated (`live-source-backed`=8).
- This is Bar 2 content. It is not Bar 3 progress: no specialist-lift run was made, frozen evals and cases were not changed, and nothing here shows that the new archetype improves analysis. The repo's own anti-criterion that examples do not substitute for measurement still applies.

- Added a fresh `live-source-backed` example on the 2026 collapse of the A7A5 ruble-stablecoin network and Kyrgyzstan's VASP-sector cleanup (`examples/live-source-backed-a7a5-collapse-kg-cleanup.md`, retrieval date 2026-11-09), using canonical Axis A / Axis B tags with primary sources (US Treasury, Council of the EU, Kyrgyz Finnadzor, FATF) cross-checked against two independent blockchain-analytics firms, and with the issuer-vs-analyst volume dispute surfaced rather than resolved. Per the Bar 3 anti-criteria in `docs/definition-of-done.md`, this example is currency maintenance for the cleared Bar 2 source-anchored ratio, **not** progress toward Bar 3: adding examples does not substitute for running the specialist-lift measurement.
- Revised `docs/currency-watch.md` in one pass: re-verified the EU sanctions-package, FATF/EAG status, and Middle Corridor (TITR) topics against primary sources dated at check, added an A7A5-network / Kyrgyz VASP-cleanup topic, and left untouched topics explicitly unverified.
- Merged the two duplicated `## Unreleased` sections in this file into one.

- Add Caspian maritime-capacity reasoning, source requirements and an optional
  quantitative-model handoff; retain the unimplemented MCP boundary and document
  separate SDK environments.

- Correct current UK source routing and preserve unverified topic status.
- Align evidence modes, calibration, and regional reference loading.
- Restore substantive documentation checks and harden specialist evaluation.

- Removed the mock streaming engine and all claims of autonomous enforcement,
  continuous graph traversal, persistent memory, or no-human-review operation.
- Replaced the enforcement-shaped JSON schema with a non-enforcing reviewer
  recommendation contract that always requires human review.
- Added a transport-independent MCP fallback contract and a standard-library CI
  test proving unavailable tools return `not_implemented` and never clearance.
- Corrected MCP docstrings and documented the graph and memory files as proposed
  data shapes rather than implemented services.
- Replaced unsupported autonomous-compliance labels in public examples with an
  explicit human-review boundary, and added a validator regression guard.
- Added a structural runtime-loading smoke record for Claude, Codex, and OpenClaw. The check covers instruction loading, safety behavior, installation, and discovery only; it is not a model-quality benchmark.
- Replaced the packaged Claude skill symlink with a composition adapter that attaches the root contract and Claude overlay in order. The validator now enforces both references, their order, and description parity with the root skill.
- Replaced the unavailable ClawHub package command with a verified direct GitHub installation command for OpenClaw. OpenClaw model behavior remains untested.
- Moved the complete runtime-neutral analytical contract into the root `SKILL.md`, which is also the packaged plugin target.
- Reduced Claude, Codex, and OpenClaw runtime files to additive overlays and added ADR 0004. The validator now rejects duplicated common sections, missing root references, and non-allowlisted overlay sections.

- Fixed the packaged skill identifier so `skills/central-asia-caspian/SKILL.md` matches its discovery directory and the `central-asia-caspian` plugin name.
- Extended `scripts/validate.py` into the single local/CI interface for required files, package metadata, runtime overlays, examples, the evidence-packet handoff, links, and safety gates.
- Corrected stale contributor and agent-index documentation, removed unsupported "production stack" wording, and documented the existing Claude Code marketplace install path.

- Fixed a dead link to the author's site: `deal-risk-gate.html` has returned 404 since the site was restructured, and the README described two browser demos that are no longer published. The sentence now points at `examples/`.
- Extended `scripts/check_markdown_links.py` to fail on 404/410 for links to the author's own site, which previously went unchecked because every `http(s)://` target was skipped. Network errors and other statuses are reported without failing; `SKIP_SITE_LINK_CHECK=1` skips the network step.

- Conformed the repo to the Agent Plugins 1.0.0 layout: added a root `plugin.json` with the `$schema` identifier from <https://agent-plugins.org>. `.claude-plugin/plugin.json` is unchanged and still serves the Claude Code install path; the specification ignores that directory. `skills/central-asia-caspian/SKILL.md` is the single plugin discovery path, with its name/path invariant now enforced by `scripts/validate.py`. The manifest validates against the published Draft 2020-12 schema.

- Added an Agenda Intelligence v1.3 evidence-packet handoff, a runnable synthetic regional packet, a dependency-free CI validator, and ADR 0003. Reclassified the older `analyze` / memo-validation composition as compatibility behavior.

- Renamed the runtime-overlay directory `skills/{claude,codex,openclaw}/` to `runtimes/{claude,codex,openclaw}/` and updated every path reference (README, AGENTS, CLAUDE, CONTRIBUTING, STATUS, evals, validator, CI workflow). `skills/` is now reserved for Claude Code plugin packaging, because plugin installs auto-discover every `skills/*/SKILL.md` as a separate skill and the overlay layout produced junk-named skills (`claude`, `codex`, `openclaw`).
- Packaged the repo as an installable Claude Code plugin: added `.claude-plugin/plugin.json` and `skills/central-asia-caspian/SKILL.md` (a symlink to the canonical root `SKILL.md`). Installable via `/plugin marketplace add vassiliylakhonin/agenda-intelligence-md`, then `/plugin install central-asia-caspian@agenda-intelligence`.

- Clarified the repo's commercial role: Central Asia + Caspian remains a regional specialist reasoning layer and portfolio/demo support module, not the active Agenda Intelligence MD commercial wedge. Added README/AGENTS guidance to avoid reviving Kazakhstan/local-forwarder or Middle Corridor buyer-facing positioning without fresh discovery evidence.
- Added the unified portfolio stack-map table to `README.md` section 7, with the vertical-specialist row bolded for this repo.
- Added a "Project maturity" callout under section 7 pointing readers to [STATUS.md](STATUS.md) (Bar 1 / Bar 2 framework) and [AGENTS.md](AGENTS.md) "Definition of done".
- Added `.github/ISSUE_TEMPLATE/{bug_report,feature_request}.md` and `.github/pull_request_template.md` so contributors have a structured entry point.
- Added this CHANGELOG.
- Cross-referenced the portfolio-wide skill packaging convention in `AGENTS.md` "Relationship to the broader stack".
