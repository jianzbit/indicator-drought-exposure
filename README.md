# RP100 drought source-quantity diagnostics

**No Singapore building-exposure indicator is produced.** The workflow retains the publisher-described quantity: modelled months with six-month SPEI <= -1.5 at a 100-year return period. It adds no month-count cutoff, exposure class or exposed-building percentage. The publisher discourages local/regional applications; Singapore samples are retained solely to audit the computation, not to assess local drought hazard.

Development stays in [jianzbit/indicator-drought-exposure](https://github.com/jianzbit/indicator-drought-exposure), branch `codex/singapore-pilot`. No BIT shared merge or publication is claimed. BIT shared integration requires a later decision after method review. The initial frozen pilot was executed on 14 November 2026; the current publisher-quantity-only workflow was revised and rerun on 16 November 2026.

## Publisher definitions and application limits

The [original IFHV HDX record](https://data.humdata.org/dataset/global-drought-hazard), resource `6744572e-d5d1-4033-9d64-c87dc565586a`, describes the selected month-count raster. The [World Bank catalogue](https://datacatalog.worldbank.org/search/dataset/0067121/global-drought-hazard-based-on-spei) republishes the matching filename. Weller and Mann (2022) modelled 1902-2018 monthly SPEI inputs; the resource is dated 30 September 2019.

| Parameter | Publisher definition for the selected layer |
| --- | --- |
| Index | Six-month SPEI |
| Upstream drought condition | SPEI <= -1.5 |
| Return period | 100 years |
| Delivered quantity | Modelled number of months meeting that SPEI condition |
| Spatial support | About 0.5-degree inputs, bilinearly resampled to about 0.0083 degrees for delivery |
| Intended scale | Global screening; publisher discourages local/regional applications |

The six-month index scale does not establish a consecutive drought duration. The return period is not a future 100-year window or a dated SSP/RCP projection. The source does not establish annual-total semantics. TIFF scale is 1, offset is 0 and band units are empty; raw values are retained in the publisher-described month unit without an added transform. Do not apply `raster_value <= -1.5` to these derived month counts.

The inspected publisher metadata supplies no building-exposure month cutoff. The former analyst-selected month scenarios and their exposed/matched percentages have been removed from current code, configuration, assignments, results and figures. Historical values and review receipts remain in Git history. No replacement threshold is introduced. Local indicator mode is disabled.

## Retained computational audit

The frozen frame contains 232,804 mapped Overture 2026-10-21.0 building records inside the selected 2016 geoBoundaries Singapore land boundary. An analyst-chosen point on surface determines both boundary membership and the containing delivered hazard pixel. All have valid sampled values: range 2.735041-2.899032 and median 2.778198 publisher-described modelled months. These are source-value diagnostics at analyst-selected sampling locations, not an official building-exposure measure or a Singapore hazard assessment. Decimal precision supports reproduction and does not imply physical accuracy.

The 100% data coverage means every selected record has a valid sample. It is not an exposure percentage, event probability, damage rate or accuracy estimate. The selected mapped frame is not a complete present-day physical building census. Approximately 0.5-degree native support prevents treating delivered fine pixels as independent building-scale hazard information. Damage, losses and water-service disruption are unmeasured. Vulnerability, regional water-system dependencies, outside-boundary exposure, unrecorded buildings and future climate change are outside this audit.

![Publisher-quantity sampling diagnostic; no local exposure indicator](results/singapore_sampling_diagnostic.png)

See [the report](results/SINGAPORE_PILOT.md), [method card](METHOD_CARD.md), [machine-readable output](results/singapore_results.json) and [source interpretation](sources/source_interpretation.json). Primary exposure count/share and annual building impact probability remain null. Geographic expansion and a global indicator have not been implemented. Expansion requires a complete reviewed partition manifest, boundary and input plan, together with adherence to the publisher's application limits.

## Reproduction and review

Use Python 3.12 and pinned direct dependencies:

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/audit_source.py --fetch
.venv/bin/python scripts/acquire_inputs.py
.venv/bin/python scripts/run_pilot.py
.venv/bin/python scripts/plot_results.py
.venv/bin/python -m pytest -q
```

The audit pins original resource identity and semantic metadata. Acquisition checks the frozen inventory and boundary, publisher ETag/length, and lossless raster window pixels, masks, scale and offset. Compared metadata bytes agree between the original and World Bank objects; this does not establish full-file equivalence. The full global file was not downloaded or checksummed. Raw inputs, source snapshots and record-level assignments stay in ignored `data/`; retained inputs allow offline replay. `--reuse-local /path/to/raw` optionally reuses inputs after identity checks. Remote retention may limit later downloads.

The 22 tests cover sampling/identity/missingness, source semantic drift, rejection of added month cutoffs, and disabled local indicator mode. All 232,804 retained samples match another GDAL path; centroid sensitivity and accounting are retained. These checks establish computational consistency only. Native-model reconstruction, independent hazard assessment and source-support aggregation sensitivity remain open.

Exact source identities/checksums are in `config/singapore.json`, `sources/source_interpretation.json`, `results/source_audit.json`, `results/source_acquisition.json` and `results/run_provenance.json`. Preserve IFHV/World Bank CC BY attribution, applicable Overture ODbL/source-lineage terms and boundary ODbL terms with reuse.

Current wording/evidence review receipts belong under `reviews/2026-11-16/official-only/`; earlier receipts apply to earlier exact wording. Forge wording approval is separate from independent scientific validation, code approval, publication and merge authorization. The personal repository is outside Forge's tracked registry; no tracked-code challenge has been issued. Strict adherence to this publisher's application limits means no local exposure result can be released from this layer.
