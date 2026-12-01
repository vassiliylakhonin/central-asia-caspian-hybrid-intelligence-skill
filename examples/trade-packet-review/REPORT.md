# Trade packet review

- **Evidence mode** · Illustrative source packet
- **Audience** · Trade operations or compliance reviewer
- **Decision** · Return this packet for clarification before proceeding.

The [synthetic packet](packet.json) contains fields transcribed from four
fictional document records for a single shipment. The audit returned
`aggregate: fail` and `human_review_required: true`. It flagged an amount
difference and a date sequence for review. The party comparison lacked a second
document naming either party.

| Check | Audit verdict | Evidence and scope |
| --- | --- | --- |
| HS code | Pass | C-101 §2–3 shows `6907.21`. The INV-101 header, PL-101 goods table and BL-101 goods table show `690721`. The values normalize to the same code. Classification of the actual goods is outside this check. |
| Amount | Fail | C-101 §2–3 shows EUR 12,580.00. The INV-101 total shows EUR 12,850.00. The difference is EUR 270.00. |
| Currency | Pass | The contract and invoice both provide EUR. The check compares the supplied codes. |
| Dates | Fail | The INV-101 header shows 2026-10-13. The BL-101 shipment date is 2026-10-12. The audit flags invoices dated after the bill of lading. |
| Parties | Needs human review | Only C-101 §2–3 names the seller and buyer. The packet lacks a second record naming either party. |
| Incoterms | Pass | The packet declares CIF and names the seller as freight payer. The tool checks the supplied payer. No insurance payer or insurance record was supplied. |

## Follow-up before release

1. Ask trade operations to reconcile the EUR 270.00 difference with an amended
   contract, an itemized invoice, or another record that explains the variance.
2. Ask the issuer to confirm the invoice issue date and whether INV-101 is an
   amendment or a replacement. Record the explanation against BL-101.
3. Compare the named parties against a second document and request the insurance
   record for the CIF shipment. Record each outcome separately.

The audit checks consistency of entered fields. Document authenticity,
classification, coverage and the decision to release the shipment require
separate review.

## Reproduce

From the repository root, install the package and run the audit on the same
input. The audit takes no credentials and reads no external data.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -e .
.venv/bin/python - <<'PY'
import json
from pathlib import Path
from central_asia_caspian_compliance_server.trade_packet import audit_trade_packet_json

packet = json.loads(Path("examples/trade-packet-review/packet.json").read_text(encoding="utf-8"))
print(json.dumps(json.loads(audit_trade_packet_json(packet)), indent=2))
PY
```

For a practitioner trial, record review time, confirmed flags, rejected flags,
and issues the tool missed. This example was generated from synthetic data.
