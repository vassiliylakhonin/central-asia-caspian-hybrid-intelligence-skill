# Kuryk → Alat: departure evidence

This worked example is synthetic. No actual shipment, sailing, port closure, operator notice or live weather is represented. The [three fixtures](cases.json) share shipment S01 and sailing leg V01.

| Evidence available | What the check can report |
| --- | --- |
| Confirmed baseline B01 and actual departure D01; weather W01 only | Departure was +18 hours relative to B01; cause unconfirmed. |
| The same evidence, plus a matching operator notice N01 | +18 hours; the operator attributed the postponement to weather. This is an attribution, not independent verification. |
| Actual departure and weather only | No comparable baseline; no delay value. |

B01 is 18 Nov 2026 14:00 in Kuryk (09:00 UTC). D01 is 19 Nov 2026 08:00 in Kuryk (03:00 UTC). Both input timestamps and their normalized UTC equivalents remain in the result.

## Run the same check

Call the MCP tool `audit_departure_delay` with `{"packet": <packet from a case in cases.json>}`. If running directly from a checkout, the regression example can be replayed without an MCP client:

```sh
PYTHONPATH=src python -m unittest discover -s tests -p test_departure_delay.py
```

The tool compares one caller-selected confirmed baseline and one actual departure. Verify that the shipment and sailing references match the documents and that the baseline is the operative booking version before use. Supply document/row identifiers in `source_ref`, and seconds-level timestamps with `Z` or an explicit numeric offset (`YYYY-MM-DDTHH:MM:SS+05:00`). Calendar dates, identifiers, event and status must qualify before a number is emitted. A negative offset is an early departure, not a delay. Scope and source identifiers are caller declarations; the check does not retrieve or authenticate records, assess fault, determine force majeure, or make a legal finding.
