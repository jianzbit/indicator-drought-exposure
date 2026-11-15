# Singapore buildings in 100-year-return-period drought zones

The private research screen counts **232,804 Overture building records (100.0% of the classified mapped frame)** where the selected RP100 raster reaches **at least one modelled drought month**. All 232,804 selected building points have valid raster values. This is conditional hazard co-location; building damage and water-service disruption are unmeasured.

Code and results are staged in [jianzbit/indicator-drought-exposure](https://github.com/jianzbit/indicator-drought-exposure), branch `codex/singapore-pilot`. The user selected this 100-year-return-period layer and Singapore. BIT shared integration requires later review and a separate decision. Forge intake `pi-d91c5cc631ef8d14b2b41bd99104c748e5227a41e14395c6d79e89b7666c3186` remains **needs review**.

![Singapore RP100 exposure screen and threshold sensitivity](results/singapore_exposure.png)

## Raster quantity and screening rule

The original [IFHV dataset on HDX](https://data.humdata.org/dataset/global-drought-hazard), resource `6744572e-d5d1-4033-9d64-c87dc565586a`, describes the selected file as the modelled number of months with **six-month SPEI <= -1.5**, for a **100-year return period**. The [World Bank catalogue](https://datacatalog.worldbank.org/search/dataset/0067121/global-drought-hazard-based-on-spei) republishes the matching filename. It uses historical 1902-2018 SPEI inputs; the original resource is dated 30 September 2019. A future SSP/RCP horizon is outside the selected estimand.

TIFF scales are 1 and offsets 0. Its band-unit metadata is empty. We interpret its unscaled values in the month unit declared by the original publisher; no additional transform is documented or applied. The compared TIFF metadata byte ranges agree between the original HDX object and the World Bank copy. This supports the metadata linkage and numeric decoding; the upstream model has not been independently reconstructed.

Two thresholds have separate roles:

| Threshold | Meaning | Origin |
| --- | --- | --- |
| Six-month SPEI <= -1.5 | Defines the drought condition already used to construct this particular layer | Original publisher's selected resource |
| RP100 modelled month count >= 1 | Defines the binary mapped-building exposure screen in this repository | Analyst-selected minimum monthly-count criterion, awaiting review |

The publisher supplies no universal building-impact cutoff. The one-month criterion is an explicit research choice; it has no calibrated relationship to building damage. The metadata does not establish that the months are consecutive or represent the total over the next century. Fractional values arise in a continuous model/resampled surface and are retained without rounding. Applying `raster_value <= -1.5` would compare the derived month count with the upstream SPEI threshold and misclassify the data.

## Singapore results and sensitivity

The inventory uses Overture **2026-10-21.0** and the selected **2016 geoBoundaries land boundary**. Each distinct building ID counts once; a point on surface determines boundary membership and the containing hazard pixel.

| Minimum RP100 modelled months | Building-point hits | Share of classified buildings | Positive-area footprint hits |
| ---: | ---: | ---: | ---: |
| 1 (primary research screen) | 232,804 | 100.0% | 232,804 |
| 2 | 232,804 | 100.0% | 232,804 |
| 3 | 0 | 0.0% | 0 |
| 6 | 0 | 0.0% | 0 |
| 12 | 0 | 0.0% | 0 |

The sampled source values range from **2.735041 to 2.899032 modelled months**. Thus a three-month criterion produces zero hits in this selected inventory. Zero hits at a stricter cutoff do not establish zero drought risk. The earlier arbitrary 2.75/2.8 software diagnostics remain in Git history; the present month-based research rule supersedes them.

The original publisher recommends global screening and **discourages local or regional applications**. Its approximately **0.5-degree source support** was bilinearly resampled to an approximately **0.0083-degree delivered grid**. This Singapore exercise falls outside that recommended application scale and supports an exploratory overlay test. It does not validate street-level hazard differences or a present-day complete physical building census.

See [the full report](results/SINGAPORE_PILOT.md), [machine-readable results](results/singapore_results.json), [source interpretation](sources/source_interpretation.json), [metadata audit](results/source_audit.json) and [the method card](METHOD_CARD.md).

## Reproduction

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

The audit checks the exact original resource, declared month-count quantity, SPEI threshold, return period and publisher applicability caveat. The resulting semantic interpretation must match the frozen configuration digest. Raw metadata changes that affect those fields require review.

Acquisition uses pinned public URLs, a frozen Overture partition manifest and a logical-record checksum. It reads a lossless window from the original global TIFF; pixel values, NoData masks, scales and offsets are checked. Publisher ETag and byte length are checked before and after reading, and the clip SHA-256 is pinned. A full-global-file checksum is unavailable because only a window was acquired. Public release retention can limit later downloads.

This execution reused a pre-existing local frozen Singapore building extract, boundary and STAC index after checking their identities. The optional `--reuse-local /path/to/raw` acquisition argument supports that route. No other repository is required at runtime. With local inputs retained, `run_pilot.py` and `plot_results.py` run offline.

The runner implements a bounded Singapore analysis. Geographic expansion requires a complete reviewed partition manifest, boundary, inventory identity and raster-window plan. Global processing has not been implemented. Raw inputs and building-level assignments stay in ignored `data/`; tracked outputs are aggregate results, code and provenance. Preserve World Bank/IFHV attribution and applicable CC BY terms, Overture ODbL terms and upstream feature lineage, and the boundary's ODbL terms with reuse.

## Review and repository provenance

Twenty adversarial computational tests passed locally. Every selected point sample agrees with a second GDAL sampling path, and counts reconcile with the frozen mapped inventory. Scientific validation, source-model reconstruction, local applicability and impact calibration remain unestablished. Review must assess those limits and the one-month screening choice before adopting the indicator or integrating it into BIT.

Forge work session `c0478d1d-fadd-44a1-a8a8-49a27b283c3d` records this revision; the initial engineering session remains in history. This personal repository is outside Forge's tracked repository registry, so its commit-consultation endpoint has not issued a challenge or code approval. Consult the exact proposed snapshot before later integration into a tracked BIT repository.
