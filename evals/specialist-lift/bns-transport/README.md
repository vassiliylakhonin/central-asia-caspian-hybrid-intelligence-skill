# Kazakhstan transport statistics extraction replay

This evaluation reads four Russian-language transport releases from Kazakhstan's
Bureau of National Statistics (BNS) and their linked workbooks. It builds the
four fields consumed by the [compact packet decision](../../../docs/compact-packet-check.md#decide-before-composing-an-answer)
from each format. A separate decimal check reconciles the reported figures
after scale conversion. Both formats come from BNS and describe the same
edition of its statistics. The replay used no model calls.

## Source records

The HTML releases are official statistical publications and the XLSX
appendices are official datasets. All eight originals were accessed on
2026-12-07. The [source records](source-records.json) retain the reported dates,
URLs, SHA-256 hashes, values, scales and exact source locators. The February
HTML displays 12 March and the workbook cover displays 16 March. For June, September and October, the publication and workbooks display the
same date in each edition.

| Reporting period | Publication | Appendix |
|---|---|---|
| January–February 2026 | [BNS HTML](https://stat.gov.kz/ru/industries/businessstatistics/stat-transport/publications/281424/) | [BNS XLSX](https://stat.gov.kz/api/iblock/element/281427/file/ru/) |
| January–June 2026 | [BNS HTML](https://stat.gov.kz/ru/industries/businessstatistics/stat-transport/publications/347696/) | [BNS XLSX](https://stat.gov.kz/api/iblock/element/347699/file/ru/) |
| January–September 2026 | [BNS HTML](https://stat.gov.kz/ru/industries/business-statistics/stat-transport/publications/352901/) | [BNS XLSX](https://stat.gov.kz/api/iblock/element/352904/file/ru/) |
| January–October 2026 | [BNS HTML](https://stat.gov.kz/ru/industries/businessstatistics/stat-transport/publications/355050/) | [BNS XLSX](https://stat.gov.kz/api/iblock/element/355053/file/ru/) |

All same-edition comparisons use the national year-to-date figures. In each edition
the HTML values are in the second and third `info-number-item__desc` cards
under “Ключевые моменты”. Workbook sheets `4.` and `5.` label the measure
and period in `A1`, the unit in `I2`, the current year in `B3`, the
year-to-date column in `D4` and the national row in `A5`. The quantity is in
`D5` on both sheets.

## Results

The extractor was frozen at `523ee8b` after development on February, using
the [protocol](protocol.md). The first October run stopped on the workbook
cover because the date and period were no longer in `A7` and `A13`. A
separate run of the frozen HTML reader rejected the October wording
“транспортом Республики Казахстан”. The adaptation locates cover fields by
their labels and accepts either national-scope phrase.

The adapted reader at `d9140aa` processed the September workbook but rejected
its freight headline because it used a decimal point (`712.1`). The parser
now accepts both decimal marks and records the original number token. After
freezing that change at `25b82a6`, the June release was fetched and passed
without an extraction change. The June release was an unseen edition of the
same series. The October and September numbers below are compatibility
reruns after fixes.

| Edition and measure | HTML | XLSX original | Packet decision |
|---|---:|---:|---|
| February freight mass | 163.3 million tonnes | 163,303.85 thousand tonnes | `SUPPORTED` |
| February freight turnover | 88.6 billion tonne-km | 88,630.42 million tonne-km | `SUPPORTED` |
| June freight mass | 462.7 million tonnes | 462,663.56 thousand tonnes | `SUPPORTED` |
| June freight turnover | 255.8 billion tonne-km | 255,817.02 million tonne-km | `SUPPORTED` |
| September freight mass | 712.1 million tonnes | 712,080.84 thousand tonnes | `SUPPORTED` |
| September freight turnover | 385.9 billion tonne-km | 385,876.31 million tonne-km | `SUPPORTED` |
| October freight mass | 796.2 million tonnes | 796,179.18 thousand tonnes | `SUPPORTED` |
| October freight turnover | 430.3 billion tonne-km | 430,267.04 million tonne-km | `SUPPORTED` |

All eight workbook quantities round to the displayed HTML values. Each of
the four mass-to-turnover comparisons returned `NEEDS_RECORD` with `measure`
and `unit` differences. Both cross-period mass comparisons (February–October
and June–September) returned `NEEDS_RECORD` with a `period` difference. The
[recorded decisions](report.json) include the converted figures.

`SUPPORTED` describes metadata comparability. The rounding fields describe
numeric agreement at the displayed precision. The reader covers the BNS
layouts and national totals documented here. Revision history and independent
corroboration would require additional evidence.

## Reproduce

Run from the repository root. The first command replays the decision and
rounding from the archived source records and is checked by repository CI.
For the second command, save the linked HTML and XLSX originals as
`feb.html`, `feb.xlsx`, `jun.html`, `jun.xlsx`, `sep.html`, `sep.xlsx`,
`oct.html` and `oct.xlsx` in a local directory. The command reruns extraction
and emits source hashes and locators along with its decisions. The extraction
also accepts `--edition jun` to rerun the June check alone.

```sh
python3 evals/specialist-lift/bns-transport/replay.py
python3 evals/specialist-lift/bns-transport/replay.py --raw-dir /path/to/bns-files
```
