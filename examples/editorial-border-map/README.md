# Editorial border map template

Evidence mode: **live-source-backed historical example**, not a live border
monitor. This is an offline example, not part of the installed skill or a
deployed map service. It creates a portrait 1080 × 1350 PNG for a report or
social post. Rendering never posts, publishes, or contacts an API.

## Rebuild the Khorgos example

From this directory, using Python 3.10+:

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python render.py fixtures/khorgos.json --output /tmp/kazakhstan-china-border.png
python -m unittest -v test_render.py
```

The fixture includes its boundary geometry and relief, so regeneration needs no
network after dependency installation. The same inputs and fonts produce the
same bytes on a given renderer version. Typography can vary with the installed
fonts. For the supplied look use URW P052 and DejaVu Sans; Pillow provides a
fallback. Do not commit generated publication files by default.

## Make the next map

1. Copy the case JSON into its own folder. Write one short geographic story.
   Set the issue date, the **measurement** years and units separately. Keep
   the model out of the role of generating coordinates, borders or figures.
2. Enter one to three sourced markers. Each needs WGS84 longitude then
   latitude, source URLs for both observations, a coordinate source, and a
   mode label. Do not combine different samples as an end-to-end estimate.
   If two published values disagree, choose and identify the source used and
   keep the discrepancy in the note.
3. Set a local extent. Export a small, WGS84 GeoJSON file. Supported features
   are a single-ring `Polygon` with `properties.role: "land"` and optional
   `fill`, or a `LineString` with role `boundary` or `context_line`. Keep
   each file beside its case JSON. For a local checkpoint map, use a
   sufficiently detailed boundary and confirm each pin is on its intended
   side; a generalized world outline can be misleading at this scale.
4. Optionally generate shaded terrain for that same extent. This is the only
   network step, uses open elevation tiles through `curl`, and is not needed
   to render a card.

   ```sh
   python -m pip install -r requirements-terrain.txt
   python prepare_terrain.py my-case/case.json --zoom 11 -o my-case/relief.png
   ```

   Put `"relief": "relief.png"` in the map object. If omitted, the renderer
   uses flat fills. Keep the extent matched to the relief image.
5. Rebuild, inspect the mobile-sized result, and confirm label placement,
   historical phrasing, units, scope, and each source link. Optional
   `position: [x,y]` overrides the default callout location using frame
   fractions. Share the PNG with the public case page for clickable sources;
   the PNG itself cannot provide clickable footnotes.

## Evidence and geographic provenance

- [CAREC CPMM presentation, slide 12](https://carecprogram.org/uploads/25th-CCC-S2a-CI-CPMM-2026-Rev.pdf#page=12):
  Nur Zholy road 16.5 → 22.0 hours, 2023 → 2024.
- [CPMM 2023 appendix](https://cpmm.carecprogram.org/uploads/CPMM-Annual-Report-2023_4th.pdf#page=94) and
  [CPMM 2024 appendix](https://www.carecinstitute.org/wp-content/uploads/2026/07/CPMM-Annual-Report-2024.pdf#page=87):
  Altynkol inbound rail 76.9 → 59.9 hours. The [2024 narrative](https://www.carecinstitute.org/wp-content/uploads/2026/07/CPMM-Annual-Report-2024.pdf#page=35)
  also reports 76.4 for 2023; the 2023 appendix is used in this graphic. See the
  [existing case and machine-readable source ledger](https://agendamcp.dpdns.org/research/kazakhstan-china-border-crossing-times).
- Boundary and site geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
  ODbL. The simplified local GeoJSON derives from the shared outer ways of
  Kazakhstan and China. The road point is the midpoint of the two listed
  road control-station nodes; the rail point is the Altynkol station node.
- Relief is derived from [Mapzen Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/),
  with [upstream attribution](https://github.com/tilezen/joerd/blob/master/docs/attribution.md).
  The archived derivatives and coordinates were prepared on 2026-12-09.
