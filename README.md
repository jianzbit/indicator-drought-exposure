# Singapore RP100 drought threshold-scenario diagnostics

**The primary building-exposure indicator is withheld.** The available evidence does not establish a month-count threshold for that indicator or local applicability in Singapore. Numerical scenario results remain available: at a cutoff of >=1 modelled month, 232,804 of 232,804 classified mapped building records match (100.0%). This percentage describes a conditional count within the selected frame.

The initial frozen pilot was executed on 14 November 2026; these diagnostics and the output schema were revised and rerun on 16 November 2026.

Development stays in [jianzbit/indicator-drought-exposure](https://github.com/jianzbit/indicator-drought-exposure), branch `codex/singapore-pilot`. BIT shared integration requires a later decision after method review. The prospective indicator remains needs review.

![Numerical month-cutoff scenarios; primary indicator withheld](results/singapore_exposure.png)

## Evidence for the one-month cutoff

The [original IFHV HDX record](https://data.humdata.org/dataset/global-drought-hazard), resource `6744572e-d5d1-4033-9d64-c87dc565586a`, describes the selected raster as a modelled month count with six-month SPEI <= -1.5 at a 100-year return period. The [World Bank catalogue](https://datacatalog.worldbank.org/search/dataset/0067121/global-drought-hazard-based-on-spei) republishes the matching filename. Historical inputs cover 1902-2018; the resource is dated 30 September 2019.

That source-defined SPEI threshold and our numerical month-count scenarios have separate roles. The supplied evidence contains no publisher recommendation, independent calibration or decision-based rationale that establishes >=1 month as a primary building-exposure cutoff. Monthly input support establishes a time unit; it does not establish that decision threshold. Damage, losses and water-service disruption are unmeasured. One month remains an analyst-selected sensitivity scenario. We have not replaced it with another unsupported primary cutoff.

TIFF scale is 1, offset is 0 and band units are empty. Unscaled values are interpreted in the publisher-described month unit; no additional transform is documented or applied. Compared metadata bytes agree between the original and World Bank objects. The upstream model, consecutive-month semantics and annual-total semantics have not been independently established. The layer does not describe the total months in the next century. Applying `raster_value <= -1.5` to these derived month counts would misuse the upstream SPEI threshold.

## Interpretation of the 100% scenario result

The frame uses Overture 2026-10-21.0 and the selected 2016 geoBoundaries Singapore land boundary. A point on surface determines both membership and the containing delivered hazard pixel. All 232,804 selected records have valid sampled values, ranging from 2.735041 to 2.899032 publisher-described modelled months. Hence every classified record exceeds 1 or 2, and none reaches 3.

| Numerical month cutoff | Point matches | Share of classified mapped records | Positive-area footprint matches |
| ---: | ---: | ---: | ---: |
| >=1 | 232,804 | 100.0% | 232,804 |
| >=2 | 232,804 | 100.0% | 232,804 |
| >=3 | 0 | 0.0% | 0 |
| >=6 | 0 | 0.0% | 0 |
| >=12 | 0 | 0.0% | 0 |

Two distinct quantities happen to equal 100%: classification coverage of this mapped frame, and the share of classified records matching the one-month scenario. Neither is a building-level event probability, damage rate or accuracy estimate. The count does not cover every physical building in present-day Singapore. Zero matches at a stricter cutoff also supplies no zero-risk conclusion. Vulnerability, regional water-system dependencies, exposure outside the boundary, unrecorded physical buildings and future climate change are outside this calculation. The one-month scenario provides no within-frame binary discrimination in this pilot.

The publisher explicitly discourages local or regional applications and recommends global screening. Approximately 0.5-degree source support was bilinearly resampled to a roughly 0.0083-degree delivered grid. This Singapore exercise is outside that recommended application scale and serves as a computational diagnostic. Fine pixel differences do not establish building-scale hazard information.

See [the report](results/SINGAPORE_PILOT.md), [method card](METHOD_CARD.md), [scenario CSV](results/threshold_sensitivity.csv), [machine-readable results](results/singapore_results.json) and [source interpretation](sources/source_interpretation.json).

## Reproduction and computational verification

Use Python 3.12 and the pinned direct dependencies:

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/audit_source.py --fetch
.venv/bin/python scripts/acquire_inputs.py
.venv/bin/python scripts/run_pilot.py
.venv/bin/python scripts/plot_results.py
.venv/bin/python -m pytest -q
```

The audit pins the original resource identity and semantic evidence. Acquisition checks the frozen building inventory and boundary, publisher ETag and length, and lossless raster window pixels, masks, scale and offset. A full-global-file checksum is unavailable because only a window was acquired. Raw inputs, metadata snapshots and building-level assignments remain under ignored `data/`. With these retained inputs, analysis and plotting run offline. The optional acquisition argument `--reuse-local /path/to/raw` reuses inputs after identity checks. Remote release retention may limit later downloads.

The 22 computational tests cover edge cases and ensure that full or zero scenario matches do not populate a primary indicator or an impact probability. All 232,804 selected samples match a second GDAL sampling path. Centroid and footprint sensitivity checks and exact source identities are retained. These checks establish computational consistency within the frozen frame.

Geographic expansion requires a complete reviewed partition manifest, boundary and input plan; global processing is unimplemented. Preserve applicable IFHV/World Bank CC BY attribution, Overture ODbL terms and feature lineage, and boundary ODbL terms with reuse.

## Review and release status

Before selecting a primary threshold, define its intended decision and establish a corresponding conceptual or empirical basis. Assess source suitability at the claimed geographic scale and boundary/inventory coverage. Damage or service-disruption claims need their own evidence. These scientific questions remain open.

Forge's review of exact wording and supplied evidence is recorded under `reviews/2026-11-16/`. Such approval does not independently validate a model, justify an unsupported cutoff, approve code or authorize merge. The personal repository is outside Forge's tracked commit registry; no Forge challenge or tracked-code approval has been issued. No BIT shared integration or publication is claimed.
