# Kazakhstan BNS transport extraction replay design

Use the Russian January–February 2026 release and its linked workbook for
development. Freeze the extractor before opening the January–October 2026
workbook or inspecting the downloaded October HTML layout. The October
publication and its headline figures were known beforehand. This tests transfer
to a second edition of the same series.

Extract national year-to-date freight mass and freight turnover independently
from each format. For HTML use the national publication heading and the two
headline cards. For XLSX require the workbook cover and the two named freight
tables, then verify the current-year headers, year-to-date column, units and
national row before reading the quantity. Keep the separate publication dates.

Expected checks:

| Pair | Expected decision | Additional check |
|---|---|---|
| HTML mass and XLSX mass within each edition | `SUPPORTED` | Converted XLSX quantity rounds to the HTML headline |
| HTML turnover and XLSX turnover within each edition | `SUPPORTED` | Converted XLSX quantity rounds to the HTML headline |
| HTML mass and XLSX turnover within each edition | `NEEDS_RECORD` | Differing fields are `measure` and `unit` |
| February HTML mass and October XLSX mass | `NEEDS_RECORD` | Differing field is `period` |

Use decimal scale conversion and half-up rounding to the precision displayed in
HTML. Record rejected layout assumptions and any adaptation after the freeze.
The two formats share a publisher and this run calls no language model.

## Follow-up after the October adaptation

Apply the already committed October-compatible extractor to September
first. Preserve the first outcome and the September source records. If
September requires a change, freeze the adapted parser before retrieving
the June release (publication 347696) and its linked workbook. Apply the same
expected comparisons and rounding checks to June. Compare June HTML mass
with September XLSX mass as an additional `period` control. Publication URLs
may be registered after the freeze. Any change in extraction logic after
accessing a release belongs to a subsequent compatibility run.
