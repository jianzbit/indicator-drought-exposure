"""Bounded mapped-building exposure diagnostics on an unresampled hazard grid."""
from __future__ import annotations

from collections import Counter
import hashlib
import json
from pathlib import Path
from uuid import UUID

import numpy as np
import pyarrow as pa
import rasterio
from rasterio.features import shapes
from rasterio.windows import Window
import shapely
from shapely.geometry import shape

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


def summarize(values, reasons, thresholds):
    thresholds = [float(t) for t in thresholds]
    if not all(np.isfinite(t) for t in thresholds) or len(set(thresholds)) != len(thresholds):
        raise ValueError("Diagnostic thresholds must be unique and finite")
    known = reasons == "valid"
    n, k = len(values), int(known.sum())
    unknown = n - k
    diagnostics = []
    for t in thresholds:
        count = int((known & (values >= t)).sum())
        diagnostics.append({
            "source_value_at_least": t,
            "building_count": count,
            "percent_classified": 100 * count / k if k else None,
            "mapped_share_lower_percent": 100 * count / n if n else None,
            "mapped_share_upper_percent": 100 * (count + unknown) / n if n else None,
        })
    return {
        "mapped_buildings": n, "classified_buildings": k,
        "unknown_buildings": unknown,
        "unknown_reasons": dict(Counter(str(r) for r in reasons[~known])),
        "coverage_percent": 100 * k / n if n else None,
        "source_value_quantiles_classified": dict(zip(
            ["min", "p25", "median", "p75", "max"],
            np.quantile(values[known], [0, .25, .5, .75, 1]).tolist())) if k else None,
        "diagnostic_thresholds": diagnostics,
    }


def valid_month_samples(values, reasons):
    """Keep source masks and mark impossible month-count observations unknown."""
    values, reasons = np.array(values, dtype=float, copy=True), np.array(reasons, dtype=object, copy=True)
    invalid = (reasons == "valid") & (~np.isfinite(values) | (values < 0))
    reasons[invalid] = "invalid_modelled_month_count"
    values[invalid] = np.nan
    return values, reasons


def month_threshold_matches(values, reasons, minimum_months):
    """Count matches to a numerical scenario, retaining invalid values as unknown."""
    if not np.isfinite(minimum_months) or minimum_months <= 0:
        raise ValueError("The month-count scenario cutoff must be positive and finite")
    values, reasons = valid_month_samples(values, reasons)
    summary = summarize(values, reasons, [minimum_months])
    threshold = summary["diagnostic_thresholds"][0]
    return {
        "minimum_modelled_months": float(minimum_months), "operator": ">=",
        "rule_status": "sensitivity_scenario_only",
        "matched_buildings": threshold["building_count"],
        "matched_percent_classified": threshold["percent_classified"],
        "mapped_share_lower_percent": threshold["mapped_share_lower_percent"],
        "mapped_share_upper_percent": threshold["mapped_share_upper_percent"],
        "mapped_buildings": summary["mapped_buildings"],
        "classified_buildings": summary["classified_buildings"],
        "unknown_buildings": summary["unknown_buildings"],
        "unknown_reasons": summary["unknown_reasons"],
    }


def indicator_summary(values, reasons, minimum_months):
    """Keep an unsupported primary indicator unavailable even if every record matches."""
    return {
        "primary_exposed_buildings": None,
        "primary_exposure": None,
        "primary_indicator_status": "withheld_pending_threshold_and_local_applicability_evidence",
        "primary_withheld_reason": "The supplied evidence does not establish a primary building-exposure month cutoff or suitability for a Singapore indicator. Numeric scenario counts remain available.",
        "selected_threshold_scenario": month_threshold_matches(values, reasons, minimum_months),
        "interpretation_of_100_percent": "Every classified mapped record in the selected historical boundary exceeds the selected numerical scenario cutoff. This is not a building impact probability, damage rate, independent hazard accuracy measure or complete physical-stock claim.",
        "annual_building_impact_probability": None,
    }


def footprint_sensitivity(dataset, geometries, thresholds):
    """Count positive-area pixel overlaps; boundary-only contact is excluded."""
    if dataset.crs != rasterio.crs.CRS.from_epsg(4326):
        raise ValueError("Footprint sensitivity requires EPSG:4326")
    if not len(geometries):
        return []
    xmin, ymin, xmax, ymax = shapely.total_bounds(geometries)
    w = rasterio.windows.from_bounds(xmin, ymin, xmax, ymax, dataset.transform)
    c0, r0 = max(0, int(np.floor(w.col_off))), max(0, int(np.floor(w.row_off)))
    c1 = min(dataset.width, int(np.ceil(w.col_off + w.width)))
    r1 = min(dataset.height, int(np.ceil(w.row_off + w.height)))
    if c1 <= c0 or r1 <= r0:
        return [{"source_value_at_least": float(t), "known_hits": 0,
                 "unknown_without_known_hit": len(geometries)} for t in thresholds]
    window = Window(c0, r0, c1 - c0, r1 - r0)
    data = dataset.read(1, window=window, masked=True)
    valid = ~np.ma.getmaskarray(data) & np.isfinite(data.data) & (data.data >= 0)

    def overlaps(mask):
        parts = [shape(g) for g, v in shapes(mask.astype("uint8"),
                 transform=dataset.window_transform(window)) if v == 1]
        region = shapely.union_all(parts)
        hit = np.zeros(len(geometries), dtype=bool)
        candidate = np.flatnonzero(shapely.intersects(geometries, region))
        hit[candidate] = shapely.area(shapely.intersection(geometries[candidate], region)) > 0
        return hit

    unknown = overlaps(~valid) | ~shapely.covers(shapely.box(*dataset.bounds), geometries)
    answer = []
    for t in thresholds:
        hit = overlaps(valid & (data.data >= t))
        n, h, u = len(geometries), int(hit.sum()), int((unknown & ~hit).sum())
        answer.append({"source_value_at_least": float(t), "known_hits": h,
                       "unknown_without_known_hit": u,
                       "mapped_share_lower_percent": 100 * h / n,
                       "mapped_share_upper_percent": 100 * (h + u) / n})
    return answer
