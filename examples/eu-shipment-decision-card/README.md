# Shipment decision card / 发运决策卡
**Synthetic example only / 仅为演示** · EU-SYN-01 · CN-PICKUP-01 → EU-WH-01 · USD · 2027-01-10 (fixture date / 示例日期)

## Decision / 决策
**Same EU warehouse, confirmed freight charges: B is USD 150 lower.**
**送达同一欧盟仓库、且运费已确认：B 方案低 150 美元。**

| Quote / 报价 | What it covers / 费用范围 | Status / 状态 |
| --- | --- | --- |
| A · USD 3,100 | To fictional terminal EU-TERM-01 / 仅到示例场站 EU-TERM-01 | Confirmed in fixture / 示例中已确认 |
| A · USD 450 | Separate last-mile leg to EU-WH-01 / 另行报价的末端送仓 | Confirmed in this scenario / 本情景中已确认 |
| A · USD 3,550 | Total for the compared freight scope / 同一运输范围的合计 | USD 3,100 + USD 450 |
| B · USD 3,400 | To EU-WH-01; no extra charge in the compared freight scope / 送至 EU-WH-01；对比范围内无额外运费 | Confirmed in fixture / 示例中已确认 |
| A · last mile unknown / 末端费用未知 | Terminal only; not comparable with B / 仅到站，不能与 B 直接比价 | **No warehouse total or ranking / 不计算到仓总价，不排序** |

**Exporter / 中国出口商：** 请让货代书面确认：是否送到 EU-WH-01？末端配送费是多少？码头操作、到仓卸货、等候是否另收费？
**EU consignee:** Confirm the receiving address, unloading responsibilities and appointment before accepting delivery terms. No receiving slot was supplied. Duties, taxes and outside-scope charges are not included in this comparison.

**Estimated or missing / 估算或缺失：** A verbal estimate is not a confirmed charge. Keep A’s last-mile amount unknown until written confirmation; no ETA, customs clearance, booking or price guarantee is implied.
口头估价不算确认费用。等书面确认后再填末端费用；本卡不提供到货时间、清关、订舱或价格保证。

## Reproduce / 复现
Send the `packet` from [decision-card.json](decision-card.json) to MCP `audit_trade_packet`. In the comparable packet, A's terminal rate is normalized by the caller to `final_warehouse` only after separately confirming that the USD 450 line reaches EU-WH-01 for the same shipment. To reproduce the incomplete case, apply `unconfirmed_a` as an overlay to A. The tool must return `needs_human_review` and omit totals and ranking. The card uses caller-supplied declarations; the tool does not establish their authenticity.

**Separate example / 独立示例:** [Kuryk → Alat departure evidence](../kuryk-alat-departure-delay/README.md) concerns a different fictional shipment. Its +18 hours is a departure comparison, not this shipment’s route, final arrival estimate, or guarantee.
