# Singapore RP100 drought threshold-scenario results

The initial frozen pilot was executed on 14 November 2026. The output schema and diagnostics were revised and rerun on 16 November 2026. Status: private numerical diagnostics; primary building-exposure indicator withheld.

## Threshold evidence and indicator status

The original IFHV [HDX resource](https://data.humdata.org/dataset/global-drought-hazard), ID `6744572e-d5d1-4033-9d64-c87dc565586a`, describes a modelled month-count surface for six-month SPEI <= -1.5 at a 100-year return period. The [World Bank catalogue](https://datacatalog.worldbank.org/search/dataset/0067121/global-drought-hazard-based-on-spei) has the matching filename. This establishes a publisher-described quantity and an upstream SPEI condition.

The supplied evidence contains no publisher recommendation, independent calibration or decision-based rationale that establishes >=1 month as a primary building-exposure threshold. Monthly input support does not supply that rationale. Damage, losses and water-service disruption are unmeasured. The one-month value remains an analyst-selected numerical scenario, alongside 2, 3, 6 and 12 months. We select no replacement primary cutoff. Machine-readable `primary_exposed_buildings`, `primary_exposure` and building-level impact probability remain null; scenario matches are stored separately.

The publisher discourages local or regional applications and recommends global screening. Approximately 0.5-degree input support was bilinearly resampled to a 0.0083-degree grid. This small-country exercise is outside that recommended application scale and supports computational exploration. Independent local hazard validity remains unestablished.

## Meaning of the 100% result

For the >=1-month numerical scenario, **232,804 of 232,804 classified mapped records match (100.0%)**. Every sampled source value is between 2.735041 and 2.899032 publisher-described modelled months, with median 2.778198. Every classified record therefore exceeds 1 or 2, while none reaches 3. Displayed decimals support computational audit and imply no corresponding physical accuracy.

The denominator is the Overture 2026-10-21.0 point-on-surface frame inside the selected 2016 geoBoundaries Singapore land boundary. It is not a probability sample or a complete present-day physical building census. Classification coverage also equals 100%, as a separate quantity: 232,804 records have valid values and 0 are unknown.

The scenario percentage supplies no building-level occurrence probability, annual impact probability, damage rate or independent hazard-accuracy estimate. The 100-year return period identifies a hazard return-level surface, from which this pipeline estimates no building-specific event probability. Vulnerability, dependency on regional water systems, exposure outside the selected boundary, unrecorded physical buildings and future climate change are outside this calculation. The one-month scenario provides no within-frame binary discrimination in this pilot. Zero matches at a stricter cutoff also supplies no zero-risk conclusion.

## Numerical sensitivity scenarios

| Numerical month cutoff | Point matches | Classified-frame match share | Positive-area footprint matches |
| ---: | ---: | ---: | ---: |
| >=1 | 232,804 | 100.0% | 232,804 |
| >=2 | 232,804 | 100.0% | 232,804 |
| >=3 | 0 | 0.0% | 0 |
| >=6 | 0 | 0.0% | 0 |
| >=12 | 0 | 0.0% | 0 |

The earlier 2.75/2.8 software diagnostics remain in Git history with no adopted impact meaning. The >=1 setting was also chosen after the initial pilot and source-unit research; it is now explicitly a scenario, with the primary indicator withheld.

## Source interpretation and encoding

Source authors are Daniel Weller and Holger Mann (2022); resource information is as of 30 September 2019 and uses 1902-2018 SPEI inputs. TIFF scale is 1, offset is 0 and band units are empty. Raw values are interpreted in the publisher-declared month unit; no extra transform is documented or applied. The GDAL metadata/NoData byte range 173042-173520 matches between the original and World Bank objects, SHA-256 `6043ec5516d8188eafd5c6bb17d3d54c76609cfc0fe3dd1a5d35978105ce6ea8`. This is a metadata-range comparison, without full-file equivalence or upstream-model reconstruction.

The layer is a derived month count. Applying `raster_value <= -1.5` would misuse the upstream SPEI condition. Metadata does not establish consecutive months, annual totals or total months over the next century. Fractional model/resampling values are retained without rounding. No dated future SSP/RCP scenario is required or claimed for the selected RP100 exercise.

## Inventory and computational checks

The bounding-box inventory contains 284,995 distinct IDs; 52,191 lie outside the selected land boundary. The retained frame contains 232,804 mapped records. No duplicate/conflicting IDs, invalid polygon geometries or missing source-lineage entries were found. Physical stock completeness and current boundary completeness remain unestablished. Building points occupy 1,000 delivered cells, which do not represent 1,000 independent native-scale hazard observations.

All 232,804 containing-pixel values match another GDAL point-sampling path; inventory and classification counts reconcile. Centroid sampling changes the exact value for 364 records on the same inventory, while the >=1 scenario still matches 232,804. Centroid-based boundary membership changes one record, yielding 232,805 records in that alternative frame. Positive-area footprint intersection matches all 232,804 at >=1; boundary-only contact is excluded.

The 22 adversarial tests include unit/return-period/severity mismatch, semantic metadata drift, malformed/conflicting identities, zero/negative/NoData/nonfinite handling, cutoff inclusion, positive-area contact and explicit prevention of full/zero scenario matches populating a primary indicator or impact probability. These checks establish computational consistency. They do not establish a justified primary cutoff, source-model accuracy or local suitability. No fitted model is used; predictive CV is inapplicable. Source-support aggregation sensitivity, native-model reconstruction and independent local reference assessment remain open.

## Review and release boundary

Forge review of exact wording and supplied evidence is recorded under `../reviews/2026-11-16/`. Its approval scope is separate from independent scientific validation, code approval, publication and merge authorization. The initial qualified method/report wording received no blocking findings. The analyst subsequently strengthened output naming and withheld the unsupported primary value; this change must not be attributed to a blocking Forge finding that did not occur.

Before release as a primary indicator, define the intended decision, establish an appropriate threshold rationale and address local applicability and inventory/boundary scope. Building-damage or water-service claims require their own evidence. Work remains in the personal private repository; no BIT shared merge or publication is claimed.

## Reproduction evidence

Run the commands in `../README.md`. Hazard-window SHA-256 is `a5953d592735cc9cee2d07c24631a297b35ba67a9863d9932e79b6019d000142`; source pixels and NoData masks were preserved. Publisher ETag and length are pinned. A full-global-file checksum is unavailable because acquisition used range requests. Overture logical extract SHA-256 is `60b0e235b657cf7e117d88351297ae5bab55013ffea14bf079bfa87559086023`.

See `source_audit.json`, `source_acquisition.json`, `run_provenance.json`, `../sources/source_interpretation.json` and `../config/singapore.json`. Raw inputs, source snapshots and record-level assignments remain in ignored `data/`. Preserve applicable CC BY attribution and ODbL/source-lineage terms with reuse.

![Numerical RP100 scenarios; primary indicator withheld](singapore_exposure.png)
