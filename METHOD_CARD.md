# Method card: publisher-quantity computational audit

Version 0.4 | Owner: Jian Zheng | Revised 16 November 2026 | Personal research repository only

The initial frozen pilot was executed on 14 November 2026. The publisher-quantity-only workflow was revised and rerun on 16 November 2026. The prospective building-exposure indicator is not produced. Local indicator mode is disabled, no analyst month cutoff is accepted, and primary exposure count/share and annual building impact probability remain null.

## Publisher boundary

The [IFHV HDX original record](https://data.humdata.org/dataset/global-drought-hazard), resource `6744572e-d5d1-4033-9d64-c87dc565586a`, defines modelled months with **six-month SPEI <= -1.5 at RP100**. The [World Bank catalogue](https://datacatalog.worldbank.org/search/dataset/0067121/global-drought-hazard-based-on-spei) republishes the matching filename. Authors: Weller and Mann (2022); resource as of 30 September 2019, inputs January 1902-December 2018. No month-count cutoff for building exposure is established in the inspected metadata.

The publisher explicitly discourages local/regional use and describes global screening as its intended application. About 0.5-degree input support was bilinearly resampled to about 0.0083 degrees for delivery. Singapore point samples therefore remain computational diagnostics outside the recommended assessment scale; they are not a local hazard assessment, an official building measure or a publisher-endorsed application. Strict source adherence includes these use limits.

## BIT ten-step disposition

| Step | Current disposition |
| --- | --- |
| 1. Concept | Preserve the source quantity and audit extraction only. Do not estimate a Singapore exposure indicator, damage, losses, service disruption or event probability. |
| 2. Data | Original resource above; frozen World Bank lossless window, Overture 2026-10-21.0, selected 2016 geoBoundaries land boundary. Historical boundary and inventory completeness limit physical-stock claims. |
| 3. Missingness | NoData/masks, nonfinite or negative month counts and outside-raster points remain unknown. Zero is valid. Coverage measures available samples, not exposure. |
| 4. Structure | Single source surface, no fitted/composite model. Shared coarse support is not independent building-level hazard information. |
| 5. Normalization | None. Retain unrounded raw values in the publisher-described month unit; TIFF scale 1, offset 0, band units absent. No additional transform is documented/applied. |
| 6. Weighting | Each distinct retained mapped building ID contributes once to the diagnostic distribution. This analyst sampling choice is not an official exposure weighting. |
| 7. Aggregation | Analyst point-on-surface membership and containing-pixel sampling audit the frozen frame. Report continuous value quantiles and available/unknown counts only; no threshold regions, exposure classes or match percentages. Exact duplicates collapse, conflicting IDs/invalid geometries fail. |
| 8. Evaluation | 22 tests cover source/identity/missingness and rejection of cutoff/local-mode drift. All 232,804 samples match a second GDAL path. Compare centroid values and boundary membership. Predictive CV is inapplicable; native-model reconstruction, independent hazard validation and source-support aggregation sensitivity remain open. |
| 9. Presentation | Show source-value distribution, units, official SPEI condition/RP100 and application limits. Range 2.735041-2.899032, median 2.778198 modelled months are computational diagnostics. Coverage is 232,804 valid, 0 unknown; no exposed count/share. Fine decimals do not establish physical accuracy. |
| 10. Relationships | No adopted indicator, parent composite, cross-hazard weighting or independence claim. Global processing is unimplemented. No BIT shared integration. |

The six-month accumulation scale is not a consecutive drought-duration rule. The metadata does not establish annual totals, total months over the next century or a future SSP/RCP horizon. Applying the signed SPEI cutoff to the derived month-count raster would be invalid. Fractional values are model/resampling outputs.

Damage, losses and water-service disruption are unmeasured. Vulnerability, regional water-system dependencies, outside-boundary exposure, unrecorded buildings and future climate change are excluded. Earlier 2.75/2.8 and 1/2/3/6/12-month analyst scenarios remain solely in Git history and historical receipts; current executable outputs contain none. No replacement cutoff is selected.

## Reproduction and review scope

Use `README.md`. Exact identity/checksum evidence is in `config/singapore.json`, `sources/source_interpretation.json`, `results/source_audit.json`, `results/source_acquisition.json` and `results/run_provenance.json`. Hazard-window SHA-256 is `a5953d592735cc9cee2d07c24631a297b35ba67a9863d9932e79b6019d000142`; logical Overture extract SHA-256 is `60b0e235b657cf7e117d88351297ae5bab55013ffea14bf079bfa87559086023`. Source pixels/masks are preserved; full global file equivalence is untested because acquisition used range requests. Preserve source licences/attribution and feature lineage with reuse.

Review receipts for current wording and supplied evidence belong under `reviews/2026-11-16/official-only/`. Earlier approvals apply to their recorded exact text. Wording approval does not independently validate a model, approve code, endorse local use or authorize publication/merge. The personal private repository is outside Forge's tracked-code registry. A local exposure result cannot be released from this layer under the publisher's stated application limits.
