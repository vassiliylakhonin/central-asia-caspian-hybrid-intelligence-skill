# Source file: docs/maritime-capacity-reasoning.md

## Distinguish the mechanisms

Trace the relevant chain before recommending an intervention:

1. **Payload constraint:** water level and port/channel geometry → permissible
   draft and specialist-assessed payload → useful capacity per departure.
   A gauge reading alone does not determine a vessel's payload allowance.
2. **Cycle constraint:** sailing, waiting, berth and wagon-handling time →
   complete round trips → annual capacity of the dedicated fleet.
3. **Interface constraint:** railway, wagon, terminal or berth allocations →
   usable directional throughput. Additional vessels may leave this unchanged.
4. **Demand constraint:** cargo segment, direction, season and shipper choice →
   achievable loading and revenue. An aggregate corridor-growth headline does
   not establish demand for a particular train ferry, Ro-Ro or container service.

These are mechanisms to test, not claims about which currently binds on a route.
Do not infer a shortage from fleet age alone, or attribute a throughput change
to low water without checking demand, downtime and interface alternatives.

# Source file: docs/maritime-capacity-reasoning.md

## Evidence to request or verify

Keep Baku–Aktau, Baku–Kuryk and Baku–Turkmenbashi distinct when in scope. Include
vessels serving the route irrespective of flag or ownership; distinguish the
fleet inventory from the vessels actually allocated and available that period.
Do not deduplicate or join vessels by name alone when stable identifiers exist.

| Question | Inspectable input |
|---|---|
| What can each vessel carry? | Vessel identity, cargo unit/type, condition and class records; specialist-approved draft/payload assumptions for the route and scenario. |
| How many productive cycles? | Dated departure/arrival and port-event records, maintenance/outage periods, operating calendar and processing times at both ends. |
| What limits interfaces? | Directional port and railway allocations, terminal and wagon constraints, other traffic and coordination rules. |
| Is demand comparable to capacity? | Cargo segment and direction, time period, source definitions, forecast method and uncertainty. |
| Who can implement a remedy? | Operator, port, railway and public-institution responsibilities, contractual dependencies, costs and decision authority. |

Differentiate vessel calls, sailings, tonnes, TEU, FEU, wagons and lane-metres.
Do not convert them using an unstated coefficient. Separate nominal design
capacity, available operating capacity, observed throughput and forecast demand.
Preserve discrepancies between operator and official statistics rather than
averaging them into an apparent consensus. AIS coverage gaps are not proof
that a vessel did not operate.

# Source file: docs/risk-archetypes.md

## 4. Beneficial ownership opacity

- **Mechanism**: layered ownership structures, nominee directors and offshore vehicles obscure the natural person ultimately benefiting from a flow.
- **Typical indicators**: nominee directors, address sharing across many entities, missing or stale BO filings, frequent ownership changes.
- **Evidence needed**: company registry records, BO disclosures, court records, leaked or open corporate datasets handled per local law.
- **False positives**: legitimate trust structures, family holdings, regulated funds.
- **Watch-next triggers**: BO-register reforms, leaks affecting regional structures, regulator sanctions on opaque entities.
- **Mitigation questions**: bank — EDD escalation rules; fintech — onboarding thresholds; investor — diligence depth on layered targets.

# Source file: docs/risk-archetypes.md

## 7. Customs / statistics anomaly

- **Mechanism**: divergence between a country's reported imports/exports and trading-partner mirror data, or between sectoral statistics and production realities.
- **Typical indicators**: large mirror-data gaps; sudden re-classification of HS codes; statistical revisions clustered around sensitive items.
- **Evidence needed**: customs data on both sides, official statistics, partner disclosures.
- **False positives**: methodology changes, classification updates, free-zone reporting differences.
- **Watch-next triggers**: continued and widening mirror gaps; cross-border investigative reporting.
- **Mitigation questions**: analyst — adjust priors; bank — corridor-level monitoring; regulator — investigative referral.

# Source file: docs/risk-archetypes.md

## 9. China / Russia / EU leverage competition

- **Mechanism**: external powers compete via finance, infrastructure, regulation, technology and influence; the regional government's bargaining power and policy mix shifts.
- **Typical indicators**: project funding patterns, technology-stack choices, regulatory alignment moves, visible diplomatic shifts.
- **Evidence needed**: project documents, official communiqués, financing terms, customs and FDI flows.
- **False positives**: rhetorical alignment without operational follow-through.
- **Watch-next triggers**: financing terms on major projects, BRI/EU/US announcements, technology-stack decisions in critical sectors.
- **Mitigation questions**: investor — alignment risk in sector; operator — tech and standards exposure; bank — funding-source transparency.

# Source file: docs/regional-logic.md

## Core rule

> Do not expand geography for decoration. Expand only when it changes the mechanism, risk exposure, leverage or decision.

If a region is not part of the transmission channel, the actor incentives, the leverage shift, or the role-based implication, it does not belong in the memo.

# Source file: docs/regional-logic.md

## What this means in practice

- Open with Central Asia. Add Caspian only when material.
- Add an external power only when its incentive, action or leverage changes the mechanism.
- If you find yourself naming a country to add color rather than to change the conclusion, cut it.
- When you do include a non-core geography, state the *specific transmission channel* it operates through.
