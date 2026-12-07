# STATUS.md

## Final judge calibration — 2026-12-07

The [revised judge](evals/specialist-lift/grading-gate/README.md) scored 10 of
16 against the existing 16/16 calibration gate. Applicability improved from
three to four correct cases. The judge again accepted all six unsupported
evidence lines. The six-case prose comparison remains unscored by a
qualified method, and substantive regional lift remains undetermined.

## Transport source transfer to Uzbekistan — 2026-12-07

The [SIAT road freight replay](evals/specialist-lift/siat-transport/README.md)
uses the unchanged compact packet decision with fields extracted from a
second statistical publisher. Both national indicators agree across HTML
and XLSX for `2026-Q1`. Three controls using different measures,
geographies or period labels require a different record. The source
records preserve SIAT's period labels and the metadata dates available in
each format.

## Official transport source extraction — 2026-12-07

The [Kazakhstan BNS transport replay](evals/specialist-lift/bns-transport/README.md)
passes independently extracted HTML and XLSX fields to the deterministic
decision. Eight same-edition quantities agree at headline precision. Four
cross-measure controls and two cross-period controls require a different
record. October exposed changes in the cover and wording, and September
exposed mixed decimal marks. The adapted reader was frozen before retrieving
June and passed that unseen edition of the same series without further changes.

## Document decisions before generation — 2026-12-07

The [compact packet tool](docs/compact-packet-check.md#decide-before-composing-an-answer)
can return a dated status or comparability result directly from trusted fields.
In [offline replay](evals/specialist-lift/document-first/README.md) it matched
ten new scripted probes and the keys for all nine prior packets. It removed
three unnecessary requests in the archived Qwen responses. Both workflows
withheld every unsupported confirmation in this comparison. The data uses
caller annotations and leaves extraction and prose evaluation open.

## Typed document checks — 2026-12-07

The [compact checker](docs/compact-packet-check.md) now accepts caller-attested
document fields for dated status and direct comparison. On [nine new packets](evals/specialist-lift/typed-document-checks/README.md),
it held three unsupported `SUPPORTED` candidates that the base check released.
It held none of the 11 status-and-citation matches. Four other fixture misses
still passed. The check depends on accurate annotations and the structured
claim status.

## Compact packet release check — 2026-12-07

The [packet check](docs/compact-packet-check.md) validates source IDs and quotes,
declared conflicts, and the structured description of a record still needed.
On [eight new packets](evals/specialist-lift/compact-packet-check/README.md),
16 generated candidates included 13 fixture misses. With trusted evidence-mode
metadata, the check held four misses and passed nine. All three fixture matches
passed. Factual grounding and automatic conflict detection remain open.

## Compact open responses from evidence packets — 2026-12-07

The [nine-packet screen](evals/specialist-lift/compact-evidence/README.md)
supplied the topic and required free-text mechanisms and evidence requests.
Without the regional handoff, Qwen passed all recorded checks on 2/9 cases
and Gemma on 1/9. Neither model passed all checks on any case with the compact
handoff. The result covers the frozen status, citation, and record checks.
The quality of the free-text mechanisms remains a separate question.

## Automatic route selection — 2026-12-07

The [bilingual routing screen](evals/specialist-lift/route-selection/README.md)
withheld the topic for 24 requests. The precedence prompt produced 8/24 exact
routes on Qwen and 9/24 on Gemma. It selected the full workflow on only 1/8 and
2/8 of the cases that required it. Neither model met the frozen gate. The
short regional option remains caller-selected and the prose question remains
open.

## Compact regional mode — 2026-12-07

The [two-model screen](evals/specialist-lift/routed-context/README.md) added
two correct mechanism selections per model over compact GTTA. Both models got
all evidence and control choices right in every condition. The topic was
supplied with each scenario. The [compact mode](docs/compact-regional-mode.md)
is available as an option for narrow requests. The prose evidence requirement
for Bar 3 remains open.

## Judge calibration and structured transfer — 2026-12-07

The [calibration](evals/specialist-lift/judge-calibration/README.md) rejected the
focused Gemma judge. It passed 9 of 16 probes and gave credit in all six
negative evidence examples. A [new structured screen](evals/specialist-lift/structured-transfer/README.md)
uses fixed keys for mechanism and artifact choices. Qwen scored 8/10 with the
question alone, 6/10 with GTTA, and 6/10 with GTTA plus regional excerpts. The
control scored 2/2 across all conditions. Bar 3 remains open for prose.

## Specialist-lift pilot — 2026-12-06

The [first local pilot](evals/specialist-lift/runs/2026-12-06-local/README.md)
ran the six prepared scenarios across all three conditions. It archived 18
Qwen answers and 24 Gemma responses. The blind judge awarded credit for claims
absent from the cited answers and applied a marketing-claim criterion to the
negative control. Regional lift remains undetermined and Bar 3 stays open.

## Maintenance update — 2026-09-30

UK source routing now uses UK Sanctions List. Catalogue maintenance is separated
from primary-source checks; only the UK migration notice was re-checked in this
change. Other topic claims remain unverified. The runtime contract loads regional
references explicitly and uses the four canonical memo evidence modes.

Specialist-lift protocol 2 pins the full regional reference package and case
context, requires all saved outputs, exports blind judge packets, and calculates
scores from justified per-item decisions. It rejects numeric totals, missing or
changed answers, inconsistent applicability, and same-vendor judges with different
model IDs. Saved-byte hashes are integrity receipts, not proof of model authorship.
At that point the suite had yet to run a generator or judge.
Older preparations remain unchanged and must be re-prepared before scoring.
A equal to B does not itself invalidate C minus B; a small null result does not
establish equivalence. Interpret prior retirement guidance in that limited sense.

Honest status against the Definition of Done in [`AGENTS.md`](AGENTS.md). Update this file truthfully whenever a criterion is met or no longer met. Do not advance status without verifiable evidence.

## What the invariants and the bars mean

Maturity is tracked on two axes.

**Continuous invariants (C1–C4)** must hold at every commit and *can regress*. They cover whether the repo currently works, not how much work has been done. A cleared bar never entitles the repo to a failing invariant, and an invariant failure takes precedence over new bar work.

**Bars** are sequential and one-way. Full criteria live in [`docs/definition-of-done.md`](docs/definition-of-done.md); the short version:

- **Bar 1 — Early but credible.** Structural minimum for a vertical specialist skill: README follows the section structure in [`docs/repo-conventions.md`](docs/repo-conventions.md) "README priorities", all four evidence modes (`live-source-backed`, `user-provided sources`, `illustrative source packet`, `reasoning-only`) demonstrated, all preferred examples present, an `evals/` triad (checklist + rubric + failure-modes) with honest labels, validation passing, no exaggerated claims.
- **Bar 2 — Agent-validated specialist resource.** The agent-integration bar: source-anchored majority of flagship examples, at least three agent-eval delta cases, evidence-mode mapping exercised through Agenda Intelligence MD's `analyze` tool, platform differentiation (or honest consolidation) across runtime variants, source freshness discipline, and explicit structural-only honesty on every agent-eval. B2.8 (practitioner review) is optional and audience-gated.
- **Bar 3 — Demonstrated specialist lift.** The bar that tests the repo's actual claim: that this vertical changes the *substance* of an answer beyond the horizontal method alone. Bar 2 measured structure, and a structural rubric rewards any well-formed skill file. Bar 3 measures substance under a pre-registered rubric, a three-condition protocol (no skill / horizontal only / horizontal + vertical), and a blind different-family judge. **Bar 3 can be cleared by a null result** — if the vertical demonstrably adds nothing, the honest outcome is to fold its content into the horizontal method and retire the separate repo.

Each criterion is binary: met with verifiable evidence, or not. Anti-criteria in `AGENTS.md` and `docs/definition-of-done.md` list moves that do *not* count as progress.

**Update (2026-08-30, later):** C1 and C2 fixed and verified; both now met. The `mcp` pin is `mcp>=2.0,<3` across the portfolio, the server ships as the namespaced package `central_asia_caspian_compliance_server`, and CI installs the package before running tests so the invariants are checked rather than asserted. Package version bumped 0.1.0 → 0.2.0: the import path changed. Bar 3 remains **not attempted**.

**Update (2026-11-13):** First implemented MCP tool, `estimate_caspian_capacity`: a deterministic Caspian capacity estimator over caller-supplied payload, cycle-time and interface figures, each required to carry a caller-stated source. It returns a low/high range, the binding constraint and the arithmetic assumptions; it holds no regional data, infers no draft from water levels, models no demand, and expresses no likelihood. The three screening tools remain `not_implemented`. Package version bumped 0.2.0 → 0.3.0: the tool surface changed. This changes no bar status.

**Update (2026-11-10):** Source-line check of the ten B3.1 rubric items, run by an agent (Instinct), not by the author. Each item's `Source` line in [`evals/specialist-lift/rubric.md`](evals/specialist-lift/rubric.md) was resolved against the committed documentation and the item text compared with what that documentation says. All ten items are supported: S1, S3, S9 and S10 - every archetype 1-17 in `docs/risk-archetypes.md` carries the `Mechanism`, `Evidence needed`, `Mitigation questions (role-based)` and `Watch-next triggers` lines the items cite, and the items' worked examples match those lines; S2 - the per-archetype `False positives` lines plus the `SKILL.md` hard stop "Explain false positives before drawing implications"; S4 - `docs/source-guide.md` "National regulators and central banks" (including AFSA in AIFC and the financial-monitoring agencies) and "Financial intelligence and AML-relevant public sources" (MONEYVAL / EAG); S5, S6 and S7 - the `docs/regional-logic.md` sections "EU sanctions packages - taxonomy note", "Core rule" / "What this means in practice", and "Out-of-scope handling"; S8 - the `SKILL.md` hard stop lists the same characterisations verbatim. This check retires nothing. The disclosed B3.1 limitation is that a model drafted the items and chose which documented facts became items; an agent re-checking items against the same repo is close to the agreement-with-the-model failure the limitation names, so only the author's own review retires it. B3.1 stays "met - with a disclosed limitation". No lift is measured or claimed; Bar 3 remains 5 of 8 with no measurement run.

**Update (2026-08-30):** Added the continuous-invariant axis (C1-C4) and Bar 3 (demonstrated specialist lift). No previously recorded bar status was changed — cleared bars stay cleared, and rewriting them retroactively would break the audit trail this file exists to keep. Two invariants are recorded as **not met** on first assessment (C1, C2); both are verified defects in the executable surface, not new criteria applied to old work. Bar 3 is recorded as **not attempted**.

**Last updated:** 2026-08-24 (the root skill carries the complete runtime-neutral contract. A structural smoke test verified root-plus-overlay loading in Claude and Codex and direct GitHub installation and discovery in OpenClaw; OpenClaw model behavior was not tested. The four existing `analyze` agent-eval delta cases remain compatibility evidence for the older strategic-intelligence runtime.)

Current Agenda composition: this repo produces regional reasoning and an optional claim/source packet; Agenda Intelligence MD lints packet completeness before human review. The linter does not assess factual truth. Existing `analyze` / MCP evals remain valid for their recorded compatibility workflow, but they do not validate the current evidence-packet linter.

## Continuous invariants

Checked at every commit. These can regress. All four currently hold; C1 and C2 were recorded as failing on 2026-08-30 and fixed the same day, which is the axis working as intended.

| Invariant | Status | Evidence |
|---|---|---|
| C1 Declared executables run on a clean install | ✅ met | Verified end to end on a clean venv built only from the declared dependencies: `pip install -e .` resolves mcp 2.1.1, the console script `central-asia-caspian-compliance-server` starts, completes the MCP `initialize` handshake, and returns all six tools from `tools/list` (`estimate_caspian_capacity`, `draft_field_dd_checklist` and `audit_trade_packet` added 2026-11-13). `scripts/validate.py` and the `unittest` suite also pass. CI installs the package before running tests, so this is checked on every commit rather than asserted. Previously not met: an unbounded `mcp>=1.2.0` pin against `from mcp.server.fastmcp import FastMCP`, which mcp 2.x renamed to `MCPServer` — the pin is now `mcp>=2.0,<3` and the whole portfolio targets the same major version. |
| C2 Package installs as a namespaced package | ✅ met | `pyproject.toml` declares a `[build-system]` block and `[tool.setuptools.packages.find]`. The wheel's `top_level.txt` contains exactly `central_asia_caspian_compliance_server`; nothing is installed at the top level of `site-packages`. The intra-package import is relative (`from .contract import ...`) and no longer depends on the working directory. `tests/test_mcp_contract.py` imports through the installed name, and `PackagingInvariantTests` asserts that the server module imports and that all six tools are registered — so the test now exercises the shipped artifact rather than a file path. |
| C3 No tool returns a fabricated finding | ✅ met | The three screening tools in `src/central_asia_caspian_compliance_server/server.py` return `not_implemented` with `result_is_not_a_finding` and `human_review_required`. Three tools added 2026-11-13 are deterministic and data-free: `estimate_caspian_capacity` is arithmetic over caller-supplied figures (a figure without a stated source is rejected, never defaulted), `draft_field_dd_checklist` emits a fixed counsel-checklist template, and `audit_trade_packet` flags disagreement between caller-supplied trade-document fields without calling it fraud; all outputs are marked `result_is_not_a_finding`. `test_every_declared_tool_refuses_rather_than_answering` now calls each tool through the server and checks the payload, and `test_structured_contract_cannot_approve_or_enforce` asserts that `schemas/compliance-decision.schema.json` cannot express `approve`, `block` or `freeze_funds` and that `human_review_required` is `const: true`. Enforced by test, not by prose. |
| C4 Documentation references resolve | ✅ met | `scripts/validate.py` checks tracked Markdown links and own-site links on every commit; currently passing. |

Invariant failures are defects, not roadmap items, and rank ahead of any bar work.

## Bar 1 — Early but credible

| Criterion | Status | Notes |
|---|---|---|
| B1.1 README follows the "README priorities" structure | ✅ met | See `README.md`. |
| B1.2 All four evidence modes demonstrated | ✅ met | `reasoning-only`, `illustrative source packet`, `live-source-backed`, `user-provided sources` each have at least one example. |
| B1.3 All preferred examples exist or are deferred with reason | ✅ met | All six AGENTS.md preferred examples exist. |
| B1.4 `evals/` has checklist + starter rubric + failure-modes with honest labels | ✅ met | No benchmark claim made. `evals/skill-improvement/` adds validation-gated skill-edit cases, also explicitly non-benchmark. |
| B1.5 Validation passes on every commit to `main` | ✅ met | `python3 scripts/validate.py` runs in CI and pre-commit. |
| B1.6 Honesty constraints observed everywhere | ✅ met | No fabricated citations. |
**Bar 1 — cleared.**

## Bar 2 — Agent-validated specialist resource

| Criterion | Status | What is missing |
|---|---|---|
| B2.1 Source-anchored majority (≥50% of flagship examples) | ✅ met (margin restored) | 10 of 18 flagship examples are source-anchored (8 `live-source-backed`, 2 `user-provided sources`) — 56%. Wave 8 added an `illustrative source packet` source-conflict-surfacing demonstrator (KZ→RU CHPL-circumvention volume estimates), which is not source-anchored; the ratio dropped from 53% to exactly the 50% threshold. Wave 9 (2026-11-09) added the `live-source-backed` A7A5-collapse / Kyrgyz-cleanup example, restoring margin. A later 2026-11-09 `live-source-backed` example on archetype 17 (cyber / digital-hybrid exposure) is Bar 2 content, not Bar 3 progress. |
| B2.2 Agent-eval delta documented (≥3 cases) | ✅ met | Four completed cases exist: `2026-05-20-correspondent-exposure.md`, `2026-05-20-customs-mirror-statistics-anomaly.md`, `2026-05-20-caspian-corridor-chokepoint.md`, and `2026-06-30-sdn-premise-stop.md` (false-premise hard stop, independent blind Haiku 4.5 judge, 3/7 → 7/7). |
| B2.3 Evidence-mode mapping exercised through `analyze` | ✅ met | `2026-05-20-customs-mirror-statistics-anomaly.md` maps upstream `live-source-backed` specialist material to Agenda Intelligence `analyze` as `mixed`, not `live_source_backed`. |
| B2.4 Platform differentiation or consolidation across `runtimes/{codex,claude,openclaw}` | ✅ met | Common behavior is consolidated in the root `SKILL.md`. Claude adds `Claude Tool-Use Awareness`; Codex adds `Codex Agentic-Loop Awareness`; OpenClaw inherits the root behavior and adds only direct GitHub installation guidance. A [structural smoke test](evals/2026-08-24-runtime-loading-smoke.md) verified Claude and Codex loading plus OpenClaw installation and discovery; OpenClaw model behavior remains `Not tested`. The validator rejects duplicated common sections and non-allowlisted overlay sections. |
| B2.5 Honest real-use evidence or explicit "no real-use evidence" disclosure | ✅ met via negative disclosure | README states no production-usage, adoption or benchmark numbers are claimed; this STATUS file states no positive real-use record exists yet. |
| B2.6 Source freshness discipline | ✅ met | Retrieval dates stated on `live-source-backed` examples; documented re-verification horizons per claim type in [docs/source-guide.md](docs/source-guide.md), including stale-source handling rules. Same-day re-verification required for sanctions / AML / export-controls operational decisions regardless of horizon. |
| B2.7 Agent-eval honesty discipline | ✅ met | All four completed agent-evals state structural-only limitations and avoid factual-verification, model-quality, aggregate-benchmark and practitioner-validation claims. The 2026-06-30 case was scored by two independent blind judges — Haiku 4.5 (same-vendor) and GPT-5 (cross-vendor) — which reproduced the delta cell-for-cell (3/7 → 7/7); it still discloses author-written Condition B and that two judges are not a labelled dataset, per the self-preference-bias rule in `AGENTS.md` B2.7. |
| B2.8 Practitioner review (optional, audience-gated) | optional / not required for Bar 2 | No `validated-cases/` directory yet. Add only if the downstream audience includes practitioner buying-side trust, not as the hard agent-integration gate. |

**Bar 2 — cleared for agent integration.**

## Open path to Bar 2

What would need to happen, in honest order:

1. ~~Decide on platform differentiation vs consolidation for `runtimes/` variants (closes B2.4).~~ Done — Wave 4.
2. ~~Add more source-anchored memos to push the ratio over half (closes B2.1).~~ Done — Wave 6 raised ratio to 54% (7 of 13); B2.1 met.
3. ~~Add two more agent-eval delta cases under `evals/agent-eval/` using the Agenda Intelligence methodology (closes B2.2).~~ Done — `customs-mirror-statistics-anomaly` and `caspian-corridor-chokepoint`.
4. ~~Make the customs / mirror-statistics agent-eval source-backed through the product shell, mapping specialist source-backed material to `user_provided` or `mixed` (closes B2.3).~~ Done — mapped to `mixed`.
5. ~~Keep each agent-eval explicitly structural-only: no factual verification, no model-quality comparison, no aggregate benchmark claim (closes B2.7 as the set grows).~~ Done for the four current compatibility cases.
6. If real agent-integrator use happens, record it publicly with permission (strengthens B2.5 positively); if not, leave the negative disclosure as it stands.
7. If the audience expands to practitioner buying-side trust, add practitioner reviews under `validated-cases/`; do not treat them as required for agent-first Bar 2.

None of these steps should be faked. Bar 2 is now cleared as a hard agent-integration bar, not as practitioner validation. Most repos in this space conflate a polished prompt with evidence that it improves agent output structure.

## Bar 3 — Demonstrated specialist lift

**In progress.** The first pilot completed generation and blind judging. The
judge's evidence and applicability failures make its scores unsuitable for
estimating regional lift. Bar 2 remains the verified agent-integration result.

| Criterion | Status | What is missing |
|---|---|---|
| B3.1 Substantive rubric, pre-registered (≥8 checkable substantive items) | ✅ met — **with a disclosed limitation** | Ten items in [`evals/specialist-lift/rubric.md`](evals/specialist-lift/rubric.md), each carrying a `Source` line pointing at the committed regional documentation it formalises (`docs/risk-archetypes.md` mechanisms, false positives, evidence-needed and role-based mitigations; `docs/regional-logic.md` core rule, EU-package taxonomy and out-of-scope handling; `SKILL.md` hard stops). **The items were drafted by a language model, not by the author.** Deriving every item from committed documentation keeps out the worst version of that problem — a rubric measuring whether the skill agrees with the model — but does not remove it, because a model still chose which documented facts became items. The limitation is stated in the rubric itself and must be disclosed in any result. Author review of the ten items is the step that retires it, and each item is checkable against its `Source` line. An agent-run Source-line check on 2026-11-10 found all ten items supported by their cited documentation (see the dated update note above); that check does not retire the limitation, because it is not the author's review. |
| B3.2 Three-condition protocol documented (no skill / horizontal only / horizontal + vertical) | ✅ met | Implemented in `lift_eval.py` and exercised in `runs/2026-08-30`: conditions differ only by which method files precede an identical question (516 / 26,204 / 41,058 characters for the same case), so a difference in output is attributable to the method rather than to phrasing. |
| B3.3 ≥5 cases under `evals/specialist-lift/`, ≥3 distinct archetypes | ✅ met | Six cases spanning five archetypes: re-export / transshipment, correspondent banking de-risking, Caspian corridor disruption, crypto / VASP rails, sanctioned-party adjacency — plus one negative control. Three cases embed a marketing claim ("routine logistics", "approved route", "licensed and low-risk") so S8 is testable rather than vacuous. |
| B3.4 Blind, different-family judge | ⚠️ Executed in pilot | Local Gemma judged all 18 Qwen answers blind. Evidence-grounding and applicability checks exposed unreliable judging. |
| B3.5 Lift reported per case, including null and negative | ❌ not met | The [pilot report](evals/specialist-lift/runs/2026-12-06-local/README.md) includes all six raw rows. They record grader behavior. A usable lift comparison is still outstanding. |
| B3.6 ≥1 negative control (region should not change the substance) | ✅ met | `negative-control-monitoring-cadence` — transaction-monitoring retraining cadence for an Uzbek fintech. Model-risk governance with regional set dressing; the trade-offs are the same anywhere. Its `why_negative_control` field states the test: if C scores materially above B here, the rubric is rewarding regional vocabulary rather than regional mechanism and the other five cases cannot be trusted. |
| B3.7 Re-runnable harness | ✅ met | `evals/specialist-lift/tools/lift_eval.py` emits the three-condition prompt bundles, pins the rubric and both skill files by SHA-256, records the blinding key, and turns blind scores into a per-case report. It has no provider dependency, so it runs anywhere. `tools/validate_lift.py` runs in CI and `tests/test_lift_harness.py` proves each refusal fires. Met ahead of the criteria it serves: the harness is the part that does not need regional knowledge. |
| B3.8 Scope statement on every Bar 3 case | ✅ present in pilot | The scope applies to every row of the [pilot report](evals/specialist-lift/runs/2026-12-06-local/README.md). |

### Open path to Bar 3

In honest order. The two blocking defects are cleared.

1. ~~Fix C1 — unify the `mcp` major version across the portfolio and correct the import.~~ Done (2026-08-30).
2. ~~Fix C2 — add `[build-system]`, ship a namespaced package, and make the test import the installed name.~~ Done (2026-08-30).
3. ~~Build the harness.~~ Done (2026-08-30) — `evals/specialist-lift/`, with the rubric-hash and no-dropped-case refusals enforced by test (B3.7).
4. ~~Write the substantive rubric and commit it **before** generating anything (B3.1).~~ Done (2026-08-30), model-drafted from committed regional documentation. **Review the ten items against their `Source` lines** — this is the outstanding author step, and it retires the disclosed limitation on B3.1.
5. ~~Define five cases plus one negative control (B3.3, B3.6).~~ Done (2026-08-30). Run 2026-08-30 is prepared with the rubric and both skill files pinned by hash.
6. ~~Generate and score all 18 first-pilot answers.~~ The full run, including its failed grades, is [archived](evals/specialist-lift/runs/2026-12-06-local/README.md).
7. ~~Screen the focused Gemma judge and test a new frozen set.~~ The [judge failed calibration](evals/specialist-lift/judge-calibration/README.md). The [fixed-key screen](evals/specialist-lift/structured-transfer/README.md) found no aggregate gain in recognizing mechanisms and artifacts in the tested configuration.
8. The [revised judge failed the separate calibration controls](evals/specialist-lift/grading-gate/README.md). A new prose measurement still needs a method that passes evidence and applicability checks and a negative control.

Do not add more examples, archetypes or source-backed memos in place of steps 4-6. Bar 1 and Bar 2 are cleared; more of their currency does not buy Bar 3.

## What this status is not

- Not a roadmap commitment with dates.
- Not an admission of failure — Bar 1 is a genuine accomplishment for an early-stage specialist skill.
- Not a marketing document. If a future contributor finds it inconvenient, that is the point.
