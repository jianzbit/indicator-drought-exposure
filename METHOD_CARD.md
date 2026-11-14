# Drought building-exposure research method

Status: personal engineering pilot, needs review. Owner: Jian Zheng. Date: 2026-11-14.

| BIT step | Recorded choice and remaining evidence |
| --- | --- |
| 1. Framework | Count distinct mapped Overture building records above declared source-value cutoffs within a selected boundary. The classified mapped frame is the share denominator. This is a model-derived screening diagnostic. Primary drought-affected and future-climate counts remain null. |
| 2. Data | Overture 2026-10-21.0, the pinned 2016 Singapore geoBoundaries land boundary, and the original World Bank six-month-SPEI, threshold -1.5, 100-year-return-period TIFF. Historical source period 1902–2018. Approximately 0.5-degree native input support, 0.0083-degree delivered grid. Band units absent; exact output encoding unresolved. |
| 3. Missingness | Raster masks, NoData, nonfinite and outside-raster values remain unknown. Observed numerical zero remains valid. Report mapped, classified and unknown counts, coverage and worst-case missing-classification bounds within the mapped frame. Those bounds exclude building omissions and hazard model error. |
| 4. Structure | Single hazard surface; component redundancy and multivariate modelling are inapplicable. Many buildings share a coarse hazard support. No independent-building statistical inference is made. |
| 5. Normalization | Raw source values retained. Percentages use classified mapped buildings, with mapped-frame bounds provided separately. No national or global ranking. |
| 6. Weighting | Each distinct mapped building ID counts once. No footprint-area, population, value or vulnerability weights. |
| 7. Aggregation | Point on surface determines both study-boundary membership and containing hazard pixel. Exact duplicate rows collapse; conflicting IDs and invalid geometries stop inventory claims for review. Counts aggregate to the selected AOI. No composite score. |
| 8. Evaluation | Adversarial unit tests, full-inventory reconciliation and a second point-sampling path. Compare centroid sampling on the same frame, centroid-based boundary membership, positive-area footprint/pixel intersection and source-value cutoff sensitivity. The 2.75 and 2.8 cutoffs were added after viewing the pilot range to exercise spatial differences; all cutoffs are exploratory. No fitted model or predictive accuracy claim, so CV is inapplicable. Native-support aggregation and geographically independent hazard reference assessment remain unperformed. |
| 9. Presentation | Report coverage, temporal mismatch, native support, diagnostic cutoff status, unknowns and null primary values alongside results. The 2016 land boundary and contemporary Overture release describe different vintages. Hazard intersection cannot demonstrate damage, water-supply interruption, vulnerability or losses. |
| 10. Relationships | Conceptual complement to other mapped-building hazard diagnostics. No validated cross-hazard aggregation, adopted indicator relationship or independence claim. |

Reproduction and source identities are recorded in `README.md`, `config/singapore.json` and `results/run_provenance.json`. The retained raster clip is lossless relative to the source window; it is not a new high-resolution drought model.
