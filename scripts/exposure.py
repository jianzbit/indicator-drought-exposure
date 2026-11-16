"""Computational sampling of the publisher's quantity, without exposure cutoffs."""
from __future__ import annotations

from collections import Counter
import hashlib
import json
from pathlib import Path
from uuid import UUID

import numpy as np
import pyarrow as pa
import rasterio
from rasterio.windows import Window
import shapely

ROOT = Path(__file__).resolve().parents[1]


def digest(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def save_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")


def deduplicate(table):
    """Collapse exact repeats; fail on malformed IDs or conflicting records."""
    retained, signatures, fingerprints = [], {}, []
    repeats = 0
    for i, row in enumerate(table.to_pylist()):
        key = row.get("id")
        if not isinstance(key, str) or str(UUID(key)) != key:
            raise ValueError("Missing or noncanonical Overture ID")
        payload = {k: v.hex() if isinstance(v, bytes) else v for k, v in row.items()}
        fp = hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        fingerprints.append((key, fp))
        if key in signatures:
            if signatures[key] != fp:
                raise ValueError(f"Conflicting records for Overture ID {key}")
            repeats += 1
        else:
            signatures[key] = fp
            retained.append(i)
    return table.take(pa.array(retained, type=pa.int64())), {
        "source_bbox_rows": table.num_rows,
        "distinct_valid_ids": len(retained),
        "identical_repeated_rows": repeats,
        "logical_extract_sha256": hashlib.sha256(json.dumps(sorted(fingerprints)).encode()).hexdigest(),
    }


def sample_points(dataset, points):
    """Use the containing pixel, with explicit unknown states and no interpolation."""
    if dataset.crs != rasterio.crs.CRS.from_epsg(4326):
        raise ValueError("This pilot requires an EPSG:4326 raster")
    values = np.full(len(points), np.nan)
    reasons = np.full(len(points), "outside_raster", dtype=object)
    rows, cols = np.full(len(points), -1), np.full(len(points), -1)
    if not len(points):
        return values, reasons, rows, cols
    xy = shapely.get_coordinates(points)
    rr, cc = map(np.asarray, rasterio.transform.rowcol(dataset.transform, xy[:, 0], xy[:, 1]))
    inside = (rr >= 0) & (rr < dataset.height) & (cc >= 0) & (cc < dataset.width)
    rows[inside], cols[inside] = rr[inside], cc[inside]
    if inside.any():
        r0, c0 = int(rr[inside].min()), int(cc[inside].min())
        r1, c1 = int(rr[inside].max()) + 1, int(cc[inside].max()) + 1
        window = Window(c0, r0, c1 - c0, r1 - r0)
        arr = dataset.read(1, window=window, masked=True)
        selected = arr[rr[inside] - r0, cc[inside] - c0]
        raw = np.asarray(selected.data, dtype=float)
        valid = ~np.ma.getmaskarray(selected) & np.isfinite(raw)
        values[inside] = np.where(valid, raw, np.nan)
        reasons[inside] = np.where(valid, "valid", "nodata_or_nonfinite")
    return values, reasons, rows, cols


def summarize(values, reasons):
    values, reasons = valid_month_samples(values, reasons)
    known = reasons == "valid"
    n, k = len(values), int(known.sum())
    unknown = n - k
    return {
        "mapped_buildings": n, "classified_buildings": k,
        "unknown_buildings": unknown,
        "unknown_reasons": dict(Counter(str(r) for r in reasons[~known])),
        "coverage_percent": 100 * k / n if n else None,
        "source_value_quantiles_classified": dict(zip(
            ["min", "p25", "median", "p75", "max"],
            np.quantile(values[known], [0, .25, .5, .75, 1]).tolist())) if k else None,
    }


def valid_month_samples(values, reasons):
    """Keep source masks and mark impossible month-count observations unknown."""
    values, reasons = np.array(values, dtype=float, copy=True), np.array(reasons, dtype=object, copy=True)
    invalid = (reasons == "valid") & (~np.isfinite(values) | (values < 0))
    reasons[invalid] = "invalid_modelled_month_count"
    values[invalid] = np.nan
    return values, reasons


def publisher_policy(config, interpretation):
    """Reject analyst cutoffs and local indicator mode in this source-bound workflow."""
    forbidden = {"diagnostic_thresholds", "selected_threshold_scenario", "primary_threshold",
                 "threshold_status", "primary_exposure"}
    if forbidden.intersection(config):
        raise ValueError("Publisher-only mode does not accept analyst exposure or month-count cutoffs")
    if config.get("analysis_mode") != "publisher_quantity_diagnostic_only" or config.get("local_indicator_enabled") is not False:
        raise ValueError("Publisher discourages local/regional use; local indicator mode is disabled")
    expected = {"unit": "modelled_months", "spei_accumulation_months": 6,
                "upstream_spei_comparison": "<=", "upstream_spei_threshold": -1.5,
                "return_period_years": 100}
    if any(interpretation.get(k) != v for k, v in expected.items()):
        raise ValueError("Publisher quantity, SPEI condition or return period differs from the selected layer")
    return {
        "analysis_mode": config["analysis_mode"],
        "publisher_parameters": expected,
        "analyst_month_count_cutoff": None,
        "local_indicator_enabled": False,
        "primary_exposed_buildings": None,
        "primary_exposure": None,
        "primary_indicator_status": "not_produced_publisher_discourages_local_or_regional_use",
        "primary_withheld_reason": "Publisher metadata provides no primary building-exposure month cutoff and discourages local/regional applications. Singapore samples are retained only as a computational diagnostic, not a local hazard assessment.",
        "annual_building_impact_probability": None,
    }
