# Corridor quote and document check (`corridor-quote-check-01`)

A manual template for reviewing a carrier or forwarder quote for one Middle Corridor (TCTC) container segment, with a worked example on public TITR 2026 tariffs. Draft v0.2, 2026-12-05.

## What this is and is not

- A **hypothesis and working template**, not a validated product. No quote parser exists; the check is manual work with an AI draft, and a human reviews before anything goes to a client.
- The worked example uses a **public price list**, not a live quote. It does not test what a forwarder would actually charge, and it does not check current availability or sanctions status.
- The document trail comes from the World Bank 2026 TCTC report text and public rules. It is **not** confirmed with a forwarder or customs broker, and it is not legal or customs advice.
- No demand test has been done. Whether anyone wants this is unknown.
- Harness classification: `evidenceClass: INTERNAL_TECHNICAL_ONLY`, `marketEvidence: NONE`. Rehearsal evidence only.
- Source retrieval date: 2026-12-05.

## Use

A client sends a quote for one segment. Return: what is included, what is not, which documents the segment needs, what to compare the price with, and what to ask the carrier.

## 1. Fields to capture from the quote

| # | Field | Why it matters |
|---|---|---|
| 1 | Origin and destination (door, station or port) | Sets the segments and the number of borders |
| 2 | Direction | Published TITR rates differ a lot by direction (see the worked example) |
| 3 | Route variant: ferry via Aktau/Kuryk, feeder via Baku (Alat or Govsan), Black Sea or Turkiye branch | TITR 2026 publishes separate tables per variant |
| 4 | Container type, size, loaded/empty, cargo class, gross weight | Tables are per container type; 20 ft over 20 t has a 1.3 coefficient; dangerous goods (IMDG) are excluded and priced case by case |
| 5 | Price, currency, quote date, valid-until date | Tariffs are set yearly; part of the rail charges is in Swiss francs and revised quarterly |
| 6 | Currency basis: which charges are in CHF, who bears the exchange risk | Not visible in a single USD total |
| 7 | Basis: all-in through rate, or per-segment pieces | A through rate can hide who issues which document |
| 8 | Application conditions: loading in wagon sets, minimum TEU, minimum number of containers for a service | The rate may not apply to a single container (see worked example) |
| 9 | Rolling stock: whose wagons and containers (COC/COC, private wagon) | Carrier-owned stock in Kazakhstan is not in the ferry rate |
| 10 | Included: rail, ferry or feeder, port handling, transshipment, guarantees, storage days | The usual source of a "cheap" quote |
| 11 | Excluded or at cost: VAT on Baku port charges for Azerbaijan cargo, Baku/Kuryk port fees, Turkey border and customs steps, KTF tracking, reloading, demurrage, surcharges, insurance | Compare like with like |
| 12 | Carriage contract: who issues each consignment note or bill of lading, and on which legs | See section 2 |
| 13 | Transit time promised: from which event to which event; weather clause | Public figures use different bases (see section 4) |
| 14 | Who the Caspian operator is and under which rate validity | Azerbaijan Caspian Shipping rates in the 2026 tables are stated valid only until 2026-03-31 |
| 15 | Liability terms and claim route | Several carriers means several claim routes |
| 16 | Payment terms | |

## 2. Document trail to check

World Bank 2026 report (PDF pp. 185-188). For a typical China-Europe landbridge shipment it counts: 10 entries or exits of customs transit regimes (one transit declaration each), 5 CIM/SMGS rail consignment notes, 2 maritime bills of lading. It adds possible CMR notes, TIR Carnets and truck transit permits if trucking is used. The count is the report's own figure for that lane, not a count for your segment.

Checklist per quote:

- [ ] Each rail leg: who issues the consignment note? The report says there is no through note across TCTC carriers, so a new note is issued at each carrier change.
- [ ] Caspian leg: a separate bill of lading from the shipping carrier, not a rail note.
- [ ] Customs transit: is the rail note accepted as the transit declaration in each country, or is a separate declaration needed? Ask the carrier, do not assume.
- [ ] Transit declaration fee: the 2026 feeder tariff notes that Kazakhstan Railways collects about USD 50 per registered transit declaration for the state budget (Government Resolution No. 631 of 2023-08-02). Count the declarations on the segment, then add it up.
- [ ] Trucking in the chain: CMR, TIR Carnet, country permits (the report names Azerbaijan, Turkiye and Uzbekistan as requiring permits; Kazakhstan exempts).
- [ ] Paper copies: the report says most TCTC countries still require paper consignment notes and TIR Carnets even where e-submission exists.
- [ ] Trade finance: rail notes are normally not negotiable. If a bank needs a document of title, ask the carrier. The Accra Convention (adopted 2025-12-15) allows negotiable cargo documents; practical use here is pilot-stage per the report.
- [ ] Field consistency across invoice, packing list, notes and declarations (HS code, amount, currency, dates, parties, Incoterms): run `audit_trade_packet`. A flag means fields disagree. It is not evidence of fraud and a pass is not clearance.

## 3. Questions to send the carrier

1. Which entity issues each transport document, and on which legs?
2. Is the rate through or per segment? What exactly is excluded?
3. Valid until when, which charges are in CHF, and what triggers a reprice?
4. Does the rate apply to my volume (wagon sets, minimum TEU, minimum containers)?
5. Which Caspian operator, and under which rate validity today?
6. Transit time from which event to which event, and what does the weather clause do?
7. Who handles customs transit in each country, how many declarations, at whose cost?
8. Single liability point, or a claim per carrier?

## 4. What to compare the quote with

- **TITR 2026 published tariff tables** (middlecorridor.com): ferry https://middlecorridor.com/images/tariffs/2026/5-en.pdf, Baku (Alat) feeder .../3-en.pdf, Baku (Govsan) feeder .../4-en.pdf. All three state "Valid from January 1 to December 31, 2026 (approved by Working Group on December 5, 2025)". Match variant, container type, direction and date first.
- **World Bank benchmark** (Chongqing-Budapest, 2023, Fig 4.1, PDF p.118): rail landbridge $9,834-10,534 per FEU, 47-50 days door to door, against $5,267 and about 45 days by sea. These are the report's modelled figures for one lane, not a market price for your segment.
- **Time bases differ**: 47-50 days (door to door, World Bank), 18-23 days (core corridor transit, SABR), and "delivery time, days" in the tariff tables, which can move with port weather. Never compare these directly.
- Reference review: [`wb-tctc-evidence-review-01`](../wb-tctc-evidence-review-01/).

## 5. Output to the client (draft, human signs off)

Three blocks: **Included / Not included**, **Documents needed on this segment (with open items)**, **Questions to the carrier**. Every number carries its source and date. Label anything not verified.

## Worked example

See [titr-2026-worked-example.md](titr-2026-worked-example.md): one 40 ft container, Altynkol to Batumi/Poti, on the three public TITR 2026 tables, and the ten gaps this run found in the first version of the template.

## Limits

- No quote parser. No demand test. No live data.
- The document list is a hypothesis to confirm with a forwarder or customs broker.
- No legal or customs advice.
- Next step: run it on one real quote and correct the checklist from what the forwarder says.
