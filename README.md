# Mapped buildings in modelled drought hazard zones

Private research staging in [jianzbit/indicator-drought-exposure](https://github.com/jianzbit/indicator-drought-exposure). Forge intake `pi-d91c5cc631ef8d14b2b41bd99104c748e5227a41e14395c6d79e89b7666c3186` is **needs review**. Work stays in this personal repository until the user has reviewed it and authorizes BIT integration.

Forge work session `ea0d2412-822f-4aef-b6b8-93dfcdd5802b` records the research. Its commit-consultation endpoint rejected the repository scope because this new personal repository is outside Forge's tracked repository registry. No consultation decision or challenge code was issued, and no code approval is claimed. Consult the actual proposed tree before later integration into a tracked BIT repository.

This engineering pilot links Overture building representative points to the World Bank's SPEI-based 100-year return-period raster. It preserves source values, missing classifications and threshold sensitivity. **A primary count of drought-affected buildings and a future-climate exposure estimate remain unavailable.**

## Source interpretation

The [World Bank catalogue](https://datacatalog.worldbank.org/search/dataset/0067121/global-drought-hazard-based-on-spei) describes extreme-value modelling using six-month SPEI from 1902–2018. A 100-year return period does not identify a future year or an SSP/RCP scenario. The published grid is about 0.0083 degrees, bilinearly resampled from approximately 0.5-degree input support. Building-level linkage retains that coarse support.

The catalogue describes modelled numbers of months associated with drought thresholds. The TIFF has no band-unit or description metadata. Exact output encoding and a defensible exposure cutoff remain unresolved. The `-1.5` in the source filename identifies the upstream SPEI threshold; applying `source_value <= -1.5` to this derived raster would misinterpret its values.

## Singapore engineering pilot

The selected 2016 geoBoundaries land boundary contains **232,804** mapped Overture building representative points from release **2026-10-21.0**. Every point has a valid source value in this pilot. This describes classification coverage of the mapped frame; physical building completeness and upstream hazard accuracy remain unestablished.

See [the pilot report](results/SINGAPORE_PILOT.md), [machine-readable results](results/singapore_results.json), [source acquisition](results/source_acquisition.json) and [the method card](METHOD_CARD.md).

## Reproduction

Use Python 3.12 and install the pinned direct dependencies:

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/acquire_inputs.py
.venv/bin/python scripts/run_pilot.py
.venv/bin/python -m pytest -q
```

Acquisition uses pinned public URLs, a frozen Overture partition manifest and an exact logical-record checksum. It reads a small window from the original global TIFF, preserves pixel values and NoData masks, checks the publisher object's ETag and byte length before and after reading, and verifies the local clip SHA-256. A full-global-file checksum is unavailable because the global file was not downloaded. Remote release retention may limit later acquisition.

For this execution, the Overture extract, boundary and STAC index were reused from an existing local frozen Singapore sample. Their checksums were verified. An optional `--reuse-local /path/to/raw` argument supports that path without depending on another repository at runtime. With inputs retained under `data/`, the analysis runs offline using the second command.

The current acquisition and runner implement a **bounded Singapore pilot**. The configuration makes its inputs and diagnostic cutoffs explicit. Extending the geography requires a reviewed complete partition manifest, boundary, inventory digest and raster-window plan; global processing has not been implemented or tested.

Raw inputs and building-level assignments stay in ignored `data/`. Tracked outputs contain aggregates, code and source identities. Catalogue hazard licensing is CC BY 4.0; Overture and the selected geoBoundaries source require applicable ODbL attribution and terms. Preserve feature-level upstream lineage with any later redistribution.

## Review before BIT integration

Review the intended temporal claim, obtain authoritative output-unit/encoding documentation, select a justified hazard cutoff and test geographically distinct AOIs. Examine Overture omissions, boundary vintage, coastal masks and sensitivity at the native hazard support. Independent scientific validation and future-scenario analysis remain open. Merge or publication approval has not been requested or granted.
