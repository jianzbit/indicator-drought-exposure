# Singapore drought-raster engineering pilot

Executed on 14 November 2026 in the owner's private personal repository. This is an exploratory computational result awaiting review.

## Inventory and coverage

The selected 2016 Singapore land boundary contains 232,804 Overture 2026-10-21.0 building representative points. All 232,804 have finite unmasked raster values; 0 are unclassified. The bounding-box candidate inventory contains 284,995 distinct IDs, of which 52,191 lie outside the selected land boundary. No duplicate IDs, invalid polygon geometries or absent source-lineage entries were found.

The sampled delivered-grid source values range from 2.735041 to 2.899032. The median is 2.778198. Buildings sample 1,000 delivered cells; the underlying approximately 0.5-degree input support is much coarser.

## Exploratory cutoff diagnostics

**These cutoffs are numerical software diagnostics. They have no adopted drought-impact interpretation.** Cutoffs 1, 2 and 3 were initial engineering choices; 2.75 and 2.8 were selected after inspecting the pilot range to exercise spatial differences. Source output encoding and a meaningful hazard cutoff remain pending.

| Source-value cutoff (>=) | Point count | Classified share | Positive-area footprint hits |
| ---: | ---: | ---: | ---: |
| 1 | 232,804 | 100.000% | 232,804 |
| 2 | 232,804 | 100.000% | 232,804 |
| 2.75 | 211,329 | 90.776% | 211,397 |
| 2.8 | 54,492 | 23.407% | 54,671 |
| 3 | 0 | 0.000% | 0 |

A count of all valid raster cells or all buildings with positive source values would primarily describe dataset coverage for this AOI. It cannot establish that all those buildings will be affected by future drought.

## Spatial checks

All 232,804 containing-pixel samples match a separate GDAL point-sampling path. Classified and unknown counts reconcile with the inventory. Centroid sampling changes the source value for 364 buildings on the same inventory. Centroid-based boundary membership changes 1 record, producing 232,805 buildings in that alternative frame. The footprint counts above require positive-area overlap, with boundary-only contact excluded. Agreement here supports these engineering checks in this AOI.

## Interpretation and outstanding review

Primary drought-affected building count: **unavailable**. Future-climate exposed building count: **unavailable**. The World Bank layer uses historical 1902–2018 SPEI inputs and a 100-year return period. No future climate scenario or horizon has been established. The TIFF's band-unit metadata is empty, while the catalogue describes modelled months; obtain authoritative encoding documentation before interpreting values physically.

The hazard surface is bilinearly resampled from coarse source support. Pixel differences at building locations do not establish building-scale hazard accuracy. Overture is a mapped inventory with uncertain omissions, and the land boundary represents 2016. Exposure cannot establish observed damage, water supply failure or causal loss. This pilot provides no independent upstream hazard validation, global run, country ranking, BIT integration approval or publication approval.

## Reproduction evidence

Eight adversarial unit tests passed locally. The lossless hazard clip has SHA-256 `a5953d592735cc9cee2d07c24631a297b35ba67a9863d9932e79b6019d000142`. Source pixel values and NoData masks were checked. The publisher ETag and byte length are pinned; a full-global-file SHA-256 is unavailable because acquisition used range requests. Overture logical extract SHA-256 is `60b0e235b657cf7e117d88351297ae5bab55013ffea14bf079bfa87559086023`.

See `source_acquisition.json`, `run_provenance.json` and `../config/singapore.json`. Raw data and building-level assignments are retained locally under ignored `data/`.
