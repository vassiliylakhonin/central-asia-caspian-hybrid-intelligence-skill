# Uzbekistan SIAT road freight replay

This replay checks whether the [compact packet decision](../../../docs/compact-packet-check.md#decide-before-composing-an-answer)
can use official transport observations from an agency and table layout beyond
the [Kazakhstan BNS series](../bns-transport/README.md). The HTML and XLSX
observations were extracted separately. The compact checker ran unchanged and
made no model calls.

## Sources and scope

The National Statistics Committee of Uzbekistan publishes both versions of
each series. These are primary statistical tables. The four files were
retrieved on 2026-12-07. The public portal identifies the data as CC BY 4.0.
The [source records](source-records.json) retain the URLs, SHA-256 hashes,
indicator codes, original values, units, date labels and locators. The HTML
badge and XLSX `F3` display 2026-11-04 for both indicators. The detailed
metadata separately shows 2026-01-19 or 2026-01-20 in HTML and XLSX `F6`.
The replay preserves both date labels without resolving their meaning.

| Indicator | Official HTML | Official XLSX |
|---|---|---|
| Road freight mass, `1.06.01.0041` | [SIAT 3249](https://siat.stat.uz/data/3249/?lang=ru) | [SIAT export](https://api.siat.stat.uz/media/uploads/sdmx/sdmx_data_3249.xlsx?v=1793766315888162156) |
| Road freight turnover, `1.06.01.0057` | [SIAT 3269](https://siat.stat.uz/data/3269/?lang=ru) | [SIAT export](https://api.siat.stat.uz/media/uploads/sdmx/sdmx_data_3269.xlsx?v=1793858601124736766) |

The two positive cases use the national row in source period `2026-Q1`.
The first quarter and the year-to-date interval through the first quarter
cover the same months. The negative period control uses the separately
labelled `2026-Q2` column. The packets preserve SIAT's period codes as
source-specific labels. Interpreting later periods as standalone quarters
or as year-to-date totals would require further documentation.

In HTML the observation is at the intersection of the named geography
and the period heading. The indicator and unit are in the metadata block.
In XLSX the national `2026-Q1` quantity is `Ma'lumot!N2`, with period in
`N1` and geography in `C2`. The Karakalpakstan control uses `N3` and
`C3`. The second period control uses `O2` and `O1`. The workbook title
and unit are in `Metama'lumot!F8` and `F10`. The shared low-level cell
reader resolves the named sheets in both the SIAT and the BNS replays.

## Results

| Case | Evidence | Packet decision |
|---|---|---|
| Same mass | Both formats give 342.2 million tonnes | `SUPPORTED` |
| Same turnover | Both formats give 5,766 million tonne-kilometres | `SUPPORTED` |
| Different measure | National mass versus national turnover | `NEEDS_RECORD` (`measure`, `unit`) |
| Different geography | Uzbekistan national mass versus Karakalpakstan mass | `NEEDS_RECORD` (`scope`) |
| Different period | National mass in `2026-Q1` versus `2026-Q2` | `NEEDS_RECORD` (`period`) |

`SUPPORTED` describes comparability of the four fields. Numeric equality
is checked separately with decimal arithmetic. The [recorded decisions](report.json)
test cross-format consistency for this publisher. Independent corroboration
of the statistics would require another source.

## Reproduce

Run from the repository root. The first command recomputes the decisions
from the archived source records and is checked by CI. For the second, save
the four originals with the names `3249.html`, `3249.xlsx`, `3269.html`
and `3269.xlsx`. The command emits the re-extracted records and decisions.
Compare hashes to identify any changes to the upstream files.

```sh
python3 evals/specialist-lift/siat-transport/replay.py
python3 evals/specialist-lift/siat-transport/replay.py --raw-dir /path/to/siat-files
```
