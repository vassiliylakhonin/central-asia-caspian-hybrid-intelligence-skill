# Worked example: public TITR 2026 tariffs (`corridor-quote-check-01`)

Case date and source retrieval date: 2026-12-05. Public price lists, not a live quote. Evidence class `INTERNAL_TECHNICAL_ONLY`, `marketEvidence: NONE`.

## Sources (all three opened and read in full)

| Table | URL | Validity stated in the PDF |
|---|---|---|
| Ferry via the Caspian, COC/COC | https://middlecorridor.com/images/tariffs/2026/5-en.pdf | January 1 to December 31, 2026 (approved by Working Group on December 5, 2025) |
| Feeder via Baku (Alat) | https://middlecorridor.com/images/tariffs/2026/3-en.pdf | same |
| Feeder via Baku (Govsan) | https://middlecorridor.com/images/tariffs/2026/4-en.pdf | same |

On the case date the tables have 26 days left. A 2027 table was not searched for.

## Example segment

One loaded 40 ft container, Altynkol to Batumi/Poti, and the reverse direction.

| Variant | Table row | Altynkol to Batumi/Poti | Days | Reverse | 
|---|---|---|---|---|
| Ferry (Aktau/Kuryk, Baku Alat) | ferry route 1 | $2,170 | 8 | $2,146 |
| Feeder via Baku (Alat) | feeder route 5 (reverse: 6) | $2,998 | 7 | $1,698 |
| Feeder via Baku (Govsan) | Govsan route 5 (reverse: 6) | $3,027 | 7 | $1,708 |

Reading it: on this segment the ferry table is about $830-860 per 40 ft below the feeder tables, for one day more. The tables set different conditions (ferry: COC/COC with two private wagons, minimum 10 TEU on the Kazakhstan rail part; feeder: other charge scope), so this is not a recommendation to pick the ferry.

## Comparison with the World Bank benchmark

The World Bank models $9,834-10,534 per FEU, 47-50 days, for Chongqing-Budapest. The TITR rows above price a segment from the Altynkol border station to a Georgian port, not door to door. The gap between roughly $2.2-3.0k and $9.8-10.5k is made of everything outside that segment (pre-carriage, terminals, brokerage, customs steps, waiting). These files do not show how big each part is. Nothing here supports "the World Bank figure is too high".

## What the first version of the checklist missed

The run was done against the first draft. Ten gaps came from the actual tariff notes; all are now in the template.

1. **CHF exposure.** Part of the rail charges is in Swiss francs, revised quarterly. No field existed for it.
2. **Conditions of application.** Wagon sets (two 20 ft or one 40 ft per platform), minimum 10 TEU on Kazakhstan rail (ferry table), ADY Express customs only above four containers (west-east), coefficient 1.3 for 20 ft over 20 t, USD 299 per TEU Caspian freight for that case (food excepted).
3. **Rolling stock.** Ferry rate is COC/COC with two private wagons; carrier stock in Kazakhstan is not in it.
4. **Exclusions.** VAT on Baku port charges for Azerbaijan cargo; Baku and Kuryk port fees listed separately (USD 40 per TEU and 75 per FEU east-west, 32 and 63 west-east); Turkey border steps, customs guarantees, KTF tracking and reloading; for the Poland route, Black Sea freight and Ukraine rail.
5. **Transit declaration fee.** About USD 50 per registered declaration collected by Kazakhstan Railways (Resolution No. 631 of 2023-08-02, feeder table notes). This ties to the World Bank count of 10 transit regimes; the number of declarations on this segment was not confirmed, so no total is given.
6. **Dangerous goods.** IMDG cargo is excluded and priced case by case.
7. **Black Sea rows.** Rates for Batumi/Poti to Constanta and Bucharest are confirmed on booking request, so the table value is not final.
8. **Expired operator validity.** Azerbaijan Caspian Shipping rates are stated valid only until 2026-03-31, a date already past. What replaced it, and which operator a quote now uses, is not in these files.
9. **Direction.** Rates differ strongly by direction ($2,998 against $1,698 on the Alat feeder), so direction is its own required field.
10. **Time basis.** "Delivery time, days" in the tables can move with port weather and is a third time basis next to 47-50 and 18-23 days.

## What this run did not test

- Document requirements for this segment (the tables contain rates, not document rules).
- Any real forwarder or carrier price.
- Whether the tables are what clients are actually quoted.
