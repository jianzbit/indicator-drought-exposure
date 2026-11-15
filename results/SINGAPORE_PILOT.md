# Singapore RP100 drought exposure research screen

Executed on 14 November 2026 in the owner's private personal repository. Status: conditional model-derived result, awaiting review.

## Result and definition

**232,804 mapped Overture building records (100.0% of the classified mapped frame)** have representative points in cells with at least **1 modelled drought month** in the selected **100-year-return-period** layer. The source condition used to construct that layer is **six-month SPEI <= -1.5**.

This is an analyst-selected binary screening definition. The publisher supplies no universal building-impact month-count cutoff. One month is an explicit minimum monthly-count criterion awaiting review; it has no calibrated relationship to direct damage or water-service failure.

## Original-source interpretation

The original IFHV [HDX dataset](https://data.humdata.org/dataset/global-drought-hazard), resource `6744572e-d5d1-4033-9d64-c87dc565586a`, describes this specific filename as a modelled month count for SPEI <= -1.5 and a 100-year return period. The [World Bank copy](https://datacatalog.worldbank.org/search/dataset/0067121/global-drought-hazard-based-on-spei) has the matching filename. Source authors are Daniel Weller and Holger Mann (2022); resource information is as of 30 September 2019 and draws on 1902-2018 SPEI data.

TIFF scale is 1, offset is 0, and band units are empty. Raw values are interpreted in the publisher-declared month unit; no additional transform is documented or applied. The GDAL metadata/NoData byte range 173042-173520 matches between the original HDX object and World Bank copy, SHA-256 `6043ec5516d8188eafd5c6bb17d3d54c76609cfc0fe3dd1a5d35978105ce6ea8`. This is a bounded metadata comparison, not a full-file comparison or upstream-model reconstruction.

The layer is not a raw signed SPEI field: `raster_value <= -1.5` is an invalid rule for these derived month counts. Metadata does not establish consecutive months, annual totals or the total months in the next century. A future SSP/RCP scenario is outside the user-selected RP100 estimand. Fractional month values are retained as continuous model/resampling outputs and are not rounded before classification.

## Inventory and coverage

The selected 2016 geoBoundaries Singapore land boundary contains 232,804 Overture 2026-10-21.0 building representative points. All 232,804 are classified; 0 are unknown. The bounding-box frame contains 284,995 distinct IDs, with 52,191 outside the selected boundary. No identical repeated records, conflicting IDs, invalid polygon geometries or missing source-lineage entries were found in this frozen input.

Sampled values range from 2.735041 to 2.899032 publisher-described modelled months; median 2.778198. The building points occupy 1,000 delivered-grid cells. Physical stock completeness, current land-boundary completeness and upstream hazard accuracy are unestablished.

## Month-count sensitivity

| Minimum modelled months (>=) | Building-point hits | Classified share | Positive-area footprint hits |
| ---: | ---: | ---: | ---: |
| 1 | 232,804 | 100.0% | 232,804 |
| 2 | 232,804 | 100.0% | 232,804 |
| 3 | 0 | 0.0% | 0 |
| 6 | 0 | 0.0% | 0 |
| 12 | 0 | 0.0% | 0 |

At one or two months all selected mapped buildings meet the screen; at three months or more none meet it. These differences follow directly from the sampled 2.735-2.899 range. Zero hits at a stricter cutoff do not establish zero drought risk. The 2.75 and 2.8 numerical diagnostics from the initial software pilot have no adopted impact meaning and remain in Git history.

## Spatial checks

All 232,804 containing-pixel samples match an independent GDAL point-sampling path. Inventory and classification counts reconcile. Centroid sampling changes the exact source value for 364 buildings on the same inventory; the primary one-month count remains 232,804. Centroid-based boundary membership changes 1 record, yielding 232,805 selected buildings in that alternative frame. Positive-area footprint intersection agrees with the primary 232,804 count; boundary-only contact is excluded.

These checks establish bounded computational consistency. Twenty adversarial unit tests passed, including incorrect source unit, return-period/severity mismatch, conflicting records, NoData/nonfinite/zero/negative count treatment, cutoff inclusion and contact-only footprint cases.

## Application limits and review

The original publisher recommends global screening and discourages local or regional applications. The approximately 0.5-degree input support is much coarser than the bilinearly resampled 0.0083-degree delivered grid. This small-country overlay is outside the publisher's recommended application scale; it supports exploratory method testing, without local hazard validation or building-scale accuracy. Native-model reconstruction and independent local reference assessment were not performed.

The 100.0% screen does not mean every building will be damaged or lose water service. Vulnerability, dependency on regional water systems, exposure outside the selected boundary, unrecorded physical buildings and future climate change are outside this calculation. Review must address intended use, the one-month definition, source applicability and boundary vintage. No BIT shared integration or publication approval is claimed.

## Reproduction and provenance

Run the commands in `../README.md`. The hazard clip is lossless relative to its source window, including its NoData mask, and has SHA-256 `a5953d592735cc9cee2d07c24631a297b35ba67a9863d9932e79b6019d000142`. Publisher ETag and byte length are pinned. A full-global-file checksum is unavailable because acquisition used range requests. Overture logical extract SHA-256 is `60b0e235b657cf7e117d88351297ae5bab55013ffea14bf079bfa87559086023`.

See `source_audit.json`, `source_acquisition.json`, `run_provenance.json`, `../sources/source_interpretation.json` and `../config/singapore.json`. Raw inputs, source snapshots and building-level assignments stay under ignored `data/`.

![Conditional Singapore screen and threshold sensitivity](singapore_exposure.png)
