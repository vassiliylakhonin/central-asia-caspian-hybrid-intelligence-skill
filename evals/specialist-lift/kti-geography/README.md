# KTI geography and shipment evidence replay

**Evidence mode for an offline run: user-provided sources.** The compact
[source record](source-records.json) was checked against UN ESCAP and the OpenStreetMap
API on 2026-12-12. It contains source locators, OSM object IDs and versions, and
hashes of the retrieved originals. The hashes do not establish truth or freshness.
The original files and individual contributor identifiers are not included.

UN ESCAP locates the Ak-Yayla–Incheh Borun interface and also lists Gorgan as a
station on the KTI railway. Both OSM nodes are tagged as stations. Only Incheh
Borun matches the researched border-interface claim; a real station on the
same route is not an interchangeable point. A route diagram can cite this
geography but cannot infer current movement, space allocation, or a booking.
For a specific departure, obtain a dated operator movement record, applicable
carrier allocation, or shipment-specific booking confirmation as appropriate.

Replay from repository root:

```sh
python evals/specialist-lift/kti-geography/replay.py
python -m unittest discover -s tests -p test_kti_geography_replay.py
```

The deterministic replay tests a narrow curated fixture. It does not geocode
arbitrary places, validate alignment or proximity, run the skill in a model,
or demonstrate specialist lift. Map data: [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
