# Singapore Drought Atlas

Local-only map matching the layout of the user's Building Landslide Atlas. It shows the publisher-described **modelled drought months at RP100 for six-month SPEI <= -1.5**, together with the frozen Overture 2026-10-21.0 building frame. There are no added month cutoffs, exposure classes or exposed-building percentages. Primary exposure remains unavailable.

The original publisher discourages local/regional use. This is a computational source inspection, **not a Singapore hazard assessment**. Native support is approximately 0.5 degrees; the approximately 0.0083-degree delivery grid was produced by bilinear resampling. The legend is continuous display colour, not official risk categories. Source pixels are clipped to the selected 2016 land boundary for display only; values are unchanged. See the repository's method card and current source interpretation for the scientific boundary.

## Run locally

From the repository root, use Python 3.12 with `requirements.txt` installed. Restore/acquire the pinned inputs using the root README when necessary, then:

```bash
.venv/bin/python scripts/prepare_atlas.py
.venv/bin/python scripts/serve_atlas.py --port 8789
```

Open <http://127.0.0.1:8789/>. The service binds to loopback and serves only the generated site and bounded inspection endpoints. Generated data and complete geometries remain in ignored `data/atlas/`. At startup, static files are copied to an OS temporary directory so cloud-backed Documents file eviction cannot interrupt later refreshes. Core source data are never served as a directory. The app works with local renderer/data; the contextual street basemap requires internet and can be disabled.

Preparation checks source identity, input checksums, the exact logical building extract, selected IDs and every month value against audited assignments. It writes all 232,804 retained point records losslessly to a 48-byte little-endian format: UUID16, longitude/latitude/months float64, source row/column int32. It does not sample records. Delivered cell values are retained exactly. See `results/atlas/build_audit.json` for the preparation receipt.

## Controls

- Singapore extent and neighbourhood shortcuts; pan/zoom; layer switches; surface opacity.
- Original source-value points at all mapped records in the selected viewport. Whole retained footprints load at zoom 14 and above. A request exceeding 12,000 intersecting polygons is refused with an explicit zoom-in message, rather than sampled. That limit affects display only.
- Click a point, footprint or delivered cell to inspect source values and identity. Footprint colour refers to the polygon's representative-point sample, not an area-weighted footprint calculation. Selecting a cell outlines its full delivered-pixel box.
- Download the selected record with lineage, source parameters and interpretation limits. Save a map PNG with legend, caveat and attribution. Copy the view hash, including layer/opacity/panel state. Loopback links work only on the computer running the service.
- Presentation mode and a compact mobile layout.

The map uses original Overture building polygons, not OpenStreetMap basemap buildings. The selected historical boundary and mapped inventory do not establish completeness of present-day physical stock. Damage, losses, water-service disruption, vulnerability, regional water dependencies and future climate change are unmeasured/excluded. Data coverage is not exposure or probability.

## Dependencies and review scope

MapLibre GL JS 6.18.0 is vendored with its BSD-3-Clause licence and hashes in `vendor/`. No Node build is required. The contextual basemap style is carried over from the user-owned reference atlas; sources are OpenFreeMap/OpenMapTiles/OpenStreetMap, with their attribution retained. Remove the OSM building layer to keep it distinct from Overture polygons. IFHV/World Bank CC BY attribution, applicable Overture ODbL/source lineage and geoBoundaries ODbL terms travel with reuse.

Current Forge receipts apply only to their exact recorded root README/method/report wording and supplied evidence; they do not approve this UI or independently validate the source model or code. This map remains in the personal repository; no BIT shared merge or public hosting is performed.
