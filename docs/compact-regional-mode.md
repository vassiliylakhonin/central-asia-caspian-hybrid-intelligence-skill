# Compact regional mode

Use this option when the caller requests a compact answer, names a single topic,
and supplies a scenario with one decision. The output identifies a plausible
mechanism and the specific record that would test it. Use the full skill
workflow for a memo, a multi-topic decision, or a conclusion that needs current
source verification or an operational determination.

Read only the sections for the named topic. If the requested topic is outside
the table, use the full reference workflow when regional analysis is needed.
When preparing a compact handoff to another model, give that model this page
and the selected sections as instructions, with the scenario in the user
message. Include the known evidence-mode label in that message.

| Topic | Sections to read |
| --- | --- |
| Caspian maritime capacity | [Distinguish the mechanisms](maritime-capacity-reasoning.md#distinguish-the-mechanisms) and the [evidence table](maritime-capacity-reasoning.md#evidence-to-request-or-verify) |
| Beneficial ownership | [Beneficial ownership opacity](risk-archetypes.md#4-beneficial-ownership-opacity) |
| Correspondent banking and payment rails | [Correspondent banking de-risking](risk-archetypes.md#3-correspondent-banking-de-risking) and [payment-rail exposure](risk-archetypes.md#12-payment-rail-exposure) |
| Customs and mirror statistics | [Customs / statistics anomaly](risk-archetypes.md#7-customs--statistics-anomaly) |
| External financing and leverage | [China / Russia / EU leverage competition](risk-archetypes.md#9-china--russia--eu-leverage-competition) and [What this means in practice](regional-logic.md#what-this-means-in-practice) |
| Whether a regional mechanism applies | [Core rule](regional-logic.md#core-rule) and [What this means in practice](regional-logic.md#what-this-means-in-practice) |

- **Mechanism** — State the causal link that affects the caller's decision.
  Mark proposed mechanisms as inference when the scenario leaves them unverified.
- **Evidence to request** — Name one record or a tightly related set of records.
  State the fields, entity, period, or direction needed to test the mechanism.
- **Evidence mode** — Use the exact label `illustrative source packet` for a
  fictional scenario with supplied facts, `user-provided sources` for actual
  supplied source material, or `reasoning-only` for a hypothetical mechanism
  without evidence. A live-source-backed conclusion uses the full workflow.

Preserve the root skill's treatment of unverified claims. If the caller
specifies an output schema, use its fields for the same judgments and evidence
mode when the schema has that field. For an explicit scope check with no
regional transmission channel, say so and address the underlying generic
mechanism if requested.

When the answer relies on a supplied document packet, use the
[compact packet check](compact-packet-check.md). For a date or comparison
question with verified structured fields, run its `--decide` path before
composing the answer and carry forward its status and sources. Otherwise check
the candidate before forwarding it. Preserve any declared conflict from the
input and keep quotations separate from the description of a record still needed.

The [two-model screen](../evals/specialist-lift/routed-context/README.md) tested
guided selection from supplied choices. Topic routing was provided in the
fixtures. The results support offering this option for narrow questions.
