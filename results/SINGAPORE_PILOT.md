# Singapore sampling audit of the RP100 source quantity

Initial frozen pilot: 14 November 2026. Publisher-quantity-only revision and replay: 16 November 2026. Status: private computational diagnostics; no Singapore exposure indicator is produced.

## Official quantity and application limits

The [original IFHV HDX record](https://data.humdata.org/dataset/global-drought-hazard), resource `6744572e-d5d1-4033-9d64-c87dc565586a`, describes modelled months with six-month SPEI <= -1.5 at a 100-year return period. The [World Bank catalogue](https://datacatalog.worldbank.org/search/dataset/0067121/global-drought-hazard-based-on-spei) republishes its matching filename. Weller and Mann (2022) used January 1902-December 2018 inputs; resource information is as of 30 September 2019.

The inspected official metadata establishes no building-exposure month cutoff. To follow the publisher-defined quantity without adding one, the current code, configuration, assignments, results and chart no longer calculate month-threshold regions, matches or exposed shares. Earlier analyst scenarios and the former 100% match result are withdrawn from current output and remain only in Git history and historical review receipts. No replacement cutoff is introduced. `primary_exposed_buildings`, `primary_exposure` and `annual_building_impact_probability` are null.

The publisher discourages local/regional applications and intends the source for global screening. Approximately 0.5-degree input support was bilinearly resampled to about 0.0083 degrees. The Singapore frame is retained to check the extraction computation, not as an official or scientifically validated local hazard assessment. Local indicator mode is disabled. Strict adherence to the source's use limits precludes releasing a Singapore exposure count from this layer.

## Retained continuous-value diagnostics

| Audit quantity | Value |
| --- | ---: |
| Selected mapped records | 232,804 |
| Records with valid samples | 232,804 |
| Unknown samples | 0 |
| Minimum sampled value | 2.735041 modelled months |
| Median sampled value | 2.778198 modelled months |
| Maximum sampled value | 2.899032 modelled months |

Values retain their exact precision in JSON/assignments. Displayed decimals support computational audit, not corresponding physical accuracy. Quantiles describe sampled mapped records; they are not an official Singapore hazard statistic. The analyst chose point-on-surface sampling; the publisher does not define an Overture-building sampling method.

Data coverage is 100% within this frozen frame, meaning every retained record has a valid sample. It is not an exposed percentage, event probability, damage rate, accuracy estimate or physical-stock completeness claim. The return period is not a future 100-year horizon; this pipeline estimates no building-specific annual occurrence/impact probability. Damage, losses and water-service disruption are unmeasured. Vulnerability, regional water-system dependencies, outside-boundary exposure, unrecorded buildings and future climate change are outside the calculation.

## Source encoding and provenance

The layer stores derived month counts, not raw signed SPEI. Do not apply `raster_value <= -1.5` to it. Six-month SPEI denotes the index scale, without establishing a consecutive drought duration. The metadata establishes neither annual-total nor next-century-total semantics. Fractional model/resampling values are retained without rounding. No dated SSP/RCP climate projection is claimed.

TIFF scale is 1, offset is 0 and band units are empty. The unit is supported by publisher metadata; no extra transform is documented/applied. GDAL metadata/NoData bytes 173042-173520 match between original and World Bank objects, SHA-256 `6043ec5516d8188eafd5c6bb17d3d54c76609cfc0fe3dd1a5d35978105ce6ea8`. This is only a metadata-range comparison, without full-file equivalence or upstream-model reconstruction.

Hazard-window SHA-256 is `a5953d592735cc9cee2d07c24631a297b35ba67a9863d9932e79b6019d000142`; source pixels/masks were preserved. Publisher ETag/length are pinned; a full-global-file checksum is unavailable because acquisition used range requests. Logical Overture extract SHA-256 is `60b0e235b657cf7e117d88351297ae5bab55013ffea14bf079bfa87559086023`.

## Inventory and computational checks

Overture release is 2026-10-21.0. Membership uses the selected 2016 geoBoundaries land boundary, ID `SGP-ADM0-21272760`, source commit `9469f09`. The bounding-box inventory contains 284,995 distinct IDs; 52,191 are outside this selected frame. No duplicate/conflicting IDs, invalid polygons or missing source-lineage entries were found. The boundary and mapped inventory do not establish completeness for present-day Singapore. Building points occupy 1,000 delivered cells, not 1,000 independent native-scale hazard observations.

All 232,804 containing-pixel samples match another GDAL path; counts reconcile. Centroid sampling changes 364 exact values on the same inventory. Centroid-based boundary membership changes one record, yielding 232,805 records in that alternative diagnostic frame. Cutoff/positive-area threshold scenarios are no longer run; their old checks remain historical evidence only.

The 22 current tests cover source quantity/SPEI/RP mismatch, semantic metadata drift, malformed/conflicting IDs, zero/negative/NoData/nonfinite handling, boundary sampling, rejection of added month cutoffs and prevention of local indicator mode. They establish computational consistency only. No fitted model is used; predictive CV is inapplicable. Native-model reconstruction, independent hazard assessment, source-support aggregation sensitivity and present-day boundary assessment remain open. This replay does not collect new observations or validate a primary indicator.

## Reproduction and review boundary

Use `../README.md`. See `source_audit.json`, `source_acquisition.json`, `run_provenance.json`, `../sources/source_interpretation.json` and `../config/singapore.json`. Raw inputs, frozen publisher metadata and record-level assignments remain in ignored `data/`. Preserve IFHV/World Bank CC BY attribution, applicable Overture ODbL/source-lineage terms and boundary ODbL terms with reuse.

Current exact-wording/supplied-evidence receipts belong under `../reviews/2026-11-16/official-only/`; historical receipts apply to their recorded text. Forge wording review is separate from independent scientific validation, code approval, publication and merge authorization. Work remains in the personal private repository. No BIT shared merge or publication is claimed; global processing is unimplemented.

![Source-value sampling diagnostic; no local exposure indicator](singapore_sampling_diagnostic.png)
