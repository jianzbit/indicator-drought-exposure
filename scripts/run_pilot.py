"""Run the frozen Singapore engineering pilot; primary exposure remains pending."""
from __future__ import annotations

import argparse
from collections import Counter
import importlib.metadata
import json
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
import rasterio
import shapely
from shapely.geometry import shape

from exposure import (ROOT, deduplicate, digest, footprint_sensitivity,
                      sample_points, save_json, summarize)


def run(config_path):
    config = json.loads(Path(config_path).read_text())
    raw = ROOT / "data/raw"
    source = json.loads((ROOT / "results/source_acquisition.json").read_text())
    if digest(raw / "drought_sgp_window.tif") != source["clip_sha256"]:
        raise ValueError("Acquired hazard clip changed")
    for name, item in config["static_inputs"].items():
        if digest(raw / name) != item["sha256"]:
            raise ValueError(f"Pinned input changed: {name}")
    table, accounting = deduplicate(pq.read_table(raw / "sgp_buildings_bbox.parquet"))
    if accounting["logical_extract_sha256"] != config["expected_logical_extract_sha256"]:
        raise ValueError("Building inventory differs from the frozen extract")
    geometries = shapely.from_wkb(table["geometry"].combine_chunks().to_numpy(zero_copy_only=False))
    valid = shapely.is_valid(geometries) & ~shapely.is_empty(geometries) & np.isin(shapely.get_type_id(geometries), [3, 6])
    if not valid.all():
        raise ValueError("Invalid/non-polygon geometry requires explicit inventory review")
    geojson = json.loads((raw / "sgp_boundary.geojson").read_text())
    boundary = shapely.union_all([shape(f["geometry"]) for f in geojson["features"]])
    if not shapely.is_valid(boundary):
        raise ValueError("Invalid study boundary")
    all_points = shapely.point_on_surface(geometries)
    inside = shapely.covers(boundary, all_points)
    frame = table.filter(pa.array(inside))
    selected, points = geometries[inside], all_points[inside]
    thresholds = config["diagnostic_thresholds"]
    with rasterio.open(raw / "drought_sgp_window.tif") as dataset:
        values, reasons, rows, cols = sample_points(dataset, points)
        baseline = summarize(values, reasons, thresholds)
        cv, cr, _, _ = sample_points(dataset, shapely.centroid(selected))
        centroid = summarize(cv, cr, thresholds)
        footprint = footprint_sensitivity(dataset, selected, thresholds)
        # Independent GDAL point-sampling path checks every retained building.
        reference = np.ma.asarray(list(dataset.sample(shapely.get_coordinates(points), masked=True)))[:, 0]
        reference_values = np.asarray(reference.data, dtype=float)
        reference_values[np.ma.getmaskarray(reference) | ~np.isfinite(reference_values)] = np.nan
        if not np.array_equal(values, reference_values, equal_nan=True):
            raise AssertionError("Point samples disagree with the independent code path")
        centroids_all = shapely.centroid(geometries)
        centroid_inside = shapely.covers(boundary, centroids_all)
        av, ar, _, _ = sample_points(dataset, centroids_all[centroid_inside])
        centroid_frame = summarize(av, ar, thresholds)
        window_origin = source["window_col_row_width_height"]
        grid_rows = np.where(rows >= 0, rows + window_origin[1], -1)
        grid_cols = np.where(cols >= 0, cols + window_origin[0], -1)
    if baseline["classified_buildings"] + baseline["unknown_buildings"] != frame.num_rows:
        raise AssertionError("Coverage does not reconcile")
    assignments = pa.table({"id": frame["id"], "source_value": values,
                             "classification_status": reasons,
                             "source_raster_row": grid_rows, "source_raster_col": grid_cols,
                             "sources": frame["sources"]})
    (ROOT / "data/derived").mkdir(parents=True, exist_ok=True)
    pq.write_table(assignments, ROOT / "data/derived/sgp_assignments.parquet", compression="zstd")
    cell_counts = Counter(zip(grid_rows.tolist(), grid_cols.tolist()))
    result = {
        "scope": "Singapore selected 2016 land boundary; engineering pilot",
        "repository": config["repository"],
        "prospective_indicator_id": config["prospective_indicator_id"],
        "overture_release": config["overture_release"],
        "study_boundary": config["study_boundary"],
        "evidence_status": "model_derived_exploratory",
        "review_required": True, "scientific_validation": "not_established",
        "future_climate_exposed_buildings": None,
        "primary_exposed_buildings": None,
        "primary_withheld_reason": "Future scenario, source encoding and meaningful exposure cutoff require review.",
        "threshold_status": config["threshold_status"],
        "baseline_point_on_surface": baseline,
        "sensitivity": {
            "centroid_same_inventory": centroid,
            "centroid_source_value_or_unknown_status_changed": int((~np.isclose(values, cv, rtol=0, atol=0, equal_nan=True)).sum()),
            "centroid_changes_boundary_membership": int((inside != centroid_inside).sum()),
            "centroid_boundary_frame": centroid_frame,
            "positive_area_footprint_same_inventory": footprint,
        },
        "accounting": {**accounting, "outside_selected_boundary": int((~inside).sum()),
                       "lineage_missing_records": int(sum(not s for s in frame["sources"].to_pylist())),
                       "sampled_delivered_grid_cells": len(cell_counts)},
        "checks": {"all_samples_match_independent_path": True,
                   "sample_comparisons": frame.num_rows, "inventory_reconciled": True},
        "hazard": config["hazard"],
    }
    save_json(ROOT / "results/singapore_results.json", result)
    save_json(ROOT / "results/run_provenance.json", {
        "config_sha256": digest(config_path),
        "input_sha256": {p.name: digest(p) for p in raw.iterdir() if p.is_file()},
        "code_sha256": {p.name: digest(p) for p in sorted((ROOT / "scripts").glob("*.py"))},
        "packages": {name: importlib.metadata.version(name) for name in ["numpy", "pyarrow", "rasterio", "shapely"]},
        "building_inventory": "Reused local pinned extract; full logical-record digest checked.",
        "hazard": "Lossless publisher window; full global file not downloaded or checksummed.",
    })
    print(json.dumps(result, indent=2))
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=ROOT / "config/singapore.json")
    run(parser.parse_args().config)
