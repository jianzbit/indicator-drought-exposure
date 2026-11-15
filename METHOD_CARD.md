# Mapped-building RP100 drought exposure research method

Version: 0.2. Owner: Jian Zheng. Date: 2026-11-14. Status: conditional personal research screen; needs review.

Primary quantity: distinct mapped Overture building representative points within the selected Singapore land boundary whose containing pixel has **RP100 modelled drought months >= 1**, in the source layer for **six-month SPEI <= -1.5**. Report counts and percentages of classified mapped records. This is potential hazard co-location.

The original IFHV HDX resource establishes the month-count quantity. The TIFF has no band-unit label and uses scale 1 / offset 0; unscaled values are interpreted in the publisher-described unit. No additional transform is documented or used. This is a metadata-supported reading of a model output. Consecutive-month, annual-total and future-century interpretations are unestablished and are not assumed.

| BIT step | Choice, evidence and limits |
| --- | --- |
| 1. Framework | The user selected the 100-year return-period layer and Singapore. At least one modelled drought month is an analyst-selected binary screening rule awaiting review; the publisher provides no calibrated building-impact cutoff. Damage, losses and water-service disruption are unmeasured. |
| 2. Data | Overture 2026-10-21.0; pinned 2016 Singapore geoBoundaries land boundary; World Bank 0067121/DR0096162, matching IFHV HDX resource 6744572e-d5d1-4033-9d64-c87dc565586a. Historical SPEI input 1902-2018, original resource as of 2019-09-30. Approximately 0.5-degree input support and 0.0083-degree bilinear delivered grid. Publisher discourages local/regional applications, so this small-country overlay is outside its recommended application scale. |
| 3. Missingness | Raster masks, NoData, nonfinite values, impossible negative month counts and outside-raster locations remain unknown. Numerical zero is a valid model output. Report mapped, classified and unknown counts; use the classified denominator and separately report mapped-frame missing-classification bounds. Those bounds exclude model error and omitted physical buildings. |
| 4. Structure | One source surface, no composite or multivariate model. Buildings sharing coarse source support are not independent hazard observations. No building-level statistical accuracy inference. |
| 5. Normalization | Retain unrounded source values in publisher-described modelled months. No normalization or ranking. Percentages use classified mapped building records. |
| 6. Weighting | Each distinct building ID counts once. No area, population, economic value or vulnerability weighting. |
| 7. Aggregation | Point on surface determines boundary membership and the containing original delivered pixel. Apply >=1 modelled month after sampling. Collapse identical duplicates; conflicting IDs and invalid geometries require review. Counts aggregate only to the selected boundary. |
| 8. Evaluation | Twenty adversarial tests; 232,804 samples match an independent GDAL point-sampling path. Inventory and classification counts reconcile. Compare centroid sampling, centroid-based boundary membership and positive-area footprint intersection. Repeat at 2, 3, 6 and 12 modelled months. Original source metadata bytes match the World Bank metadata range; a full-file comparison is not claimed. No model fitting, so CV is inapplicable. Native-model reconstruction, local reference accuracy, current-boundary assessment and source-support aggregation sensitivity remain open. |
| 9. Presentation | Primary result 232,804 of 232,804 classified mapped buildings (100.0%) at >=1 modelled month; zero unknown in this frame. >=2 months also yields 232,804; >=3, >=6 and >=12 yield zero. Display threshold dependence, publisher scale caveat, temporal support, boundary vintage and unvalidated physical completeness beside the result. Zero hits at a stricter threshold do not establish zero risk. |
| 10. Relationships | Potential complement to other mapped-building hazard screens. No adopted cross-hazard weighting, validated parent composite or independent source relationship. |

The rule was specified after the initial pilot and original-source unit research. It is a minimum monthly-count convention, with all selected thresholds and their results disclosed. The earlier 2.75/2.8 arbitrary software cutoffs remain in Git history and have no adopted impact meaning.

Reproduce using the commands in `README.md`. Source evidence and exact checksums are in `sources/source_interpretation.json`, `results/source_audit.json`, `results/source_acquisition.json`, `config/singapore.json` and `results/run_provenance.json`. The result remains in the owner's private repository pending review; BIT integration and publication are separate decisions.
