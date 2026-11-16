"""Count RP100 month-cutoff scenario matches; withhold an unsupported primary indicator."""
from __future__ import annotations

import argparse
from collections import Counter
import csv
import importlib.metadata
import json
from pathlib import Path
import sys

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
import rasterio
import shapely
from shapely.geometry import shape

from exposure import (ROOT, deduplicate, digest, footprint_sensitivity, indicator_summary, month_threshold_matches,
                      sample_points, save_json, summarize, valid_month_samples)


def run(config_path):
    config = json.loads(Path(config_path).read_text())
    raw = ROOT / "data/raw"
    source = json.loads((ROOT / "results/source_acquisition.json").read_text())
    interpretation_path = ROOT / "sources/source_interpretation.json"
    if digest(interpretation_path) != config["source_interpretation_sha256"]:
        raise ValueError("Reviewed source interpretation changed")
    interpretation = json.loads(interpretation_path.read_text())
    scenario = config["selected_threshold_scenario"]
    minimum_months = scenario["minimum_modelled_months"]
    if scenario["status"] != "sensitivity_scenario_only" or config["primary_threshold"] is not None:
        raise ValueError("This unvalidated pilot supports scenarios only; a primary threshold requires a separate evidence review")
    if source.get("scales") != [1.0] or source.get("offsets") != [0.0]:
        raise ValueError("Unexpected TIFF scaling; revise the numeric decoding first")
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
        values, reasons = valid_month_samples(values, reasons)
        indicator = indicator_summary(values, reasons, minimum_months)
        baseline = summarize(values, reasons, thresholds)
        cv, cr, _, _ = sample_points(dataset, shapely.centroid(selected))
        cv, cr = valid_month_samples(cv, cr)
        centroid = summarize(cv, cr, thresholds)
        centroid_scenario = month_threshold_matches(cv, cr, minimum_months)
        footprint = footprint_sensitivity(dataset, selected, thresholds)
        # Independent GDAL point-sampling path checks every retained building.
        reference = np.ma.vstack(list(dataset.sample(shapely.get_coordinates(points), masked=True)))[:, 0]
        reference_values = np.asarray(reference.data, dtype=float)
        reference_values[np.ma.getmaskarray(reference) | ~np.isfinite(reference_values) | (reference_values < 0)] = np.nan
        if not np.array_equal(values, reference_values, equal_nan=True):
            raise AssertionError("Point samples disagree with the independent code path")
        centroids_all = shapely.centroid(geometries)
        centroid_inside = shapely.covers(boundary, centroids_all)
        av, ar, _, _ = sample_points(dataset, centroids_all[centroid_inside])
        av, ar = valid_month_samples(av, ar)
        centroid_frame = summarize(av, ar, thresholds)
        window_origin = source["window_col_row_width_height"]
        grid_rows = np.where(rows >= 0, rows + window_origin[1], -1)
        grid_cols = np.where(cols >= 0, cols + window_origin[0], -1)
    if baseline["classified_buildings"] + baseline["unknown_buildings"] != frame.num_rows:
        raise AssertionError("Coverage does not reconcile")
    assignments = pa.table({"id": frame["id"], "source_value": values,
                             "modelled_drought_months": values,
                             "matches_selected_threshold_scenario": pa.array([bool(v >= minimum_months) if r == "valid" and np.isfinite(v) and v >= 0 else None
                                                           for v, r in zip(values, reasons)], type=pa.bool_()),
                             "classification_status": reasons,
                             "source_raster_row": grid_rows, "source_raster_col": grid_cols,
                             "sources": frame["sources"]})
    (ROOT / "data/derived").mkdir(parents=True, exist_ok=True)
    pq.write_table(assignments, ROOT / "data/derived/sgp_assignments.parquet", compression="zstd")
    cell_counts = Counter(zip(grid_rows.tolist(), grid_cols.tolist()))
    result = {
        "scope": "Singapore selected 2016 land boundary; numerical RP100 month-cutoff scenario diagnostics",
        "repository": config["repository"],
        "prospective_indicator_id": config["prospective_indicator_id"],
        "overture_release": config["overture_release"],
        "study_boundary": config["study_boundary"],
        "evidence_status": "model_derived_exploratory",
        "review_required": True, "scientific_validation": "not_established",
        "temporal_claim": "Current mapped Overture inventory overlaid with a historically based 100-year-return-period hazard surface; no SSP/RCP horizon is required or claimed.",
        **indicator,
        "source_interpretation": interpretation,
        "source_evidence_status": "original_publisher_resource_metadata_supported",
        "application_scale_status": "Exploratory small-country overlay outside the publisher's recommended global screening scale; local/regional application is discouraged by the publisher.",
        "building_damage_or_service_disruption_estimate": None,
        "threshold_status": config["threshold_status"],
        "baseline_point_on_surface": baseline,
        "sensitivity": {
            "centroid_same_inventory": centroid,
            "centroid_selected_scenario_same_inventory": centroid_scenario,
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
    with (ROOT / "results/threshold_sensitivity.csv").open("w") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["numerical_month_cutoff", "point_matches", "matched_percent_classified",
                         "positive_area_footprint_matches", "unknown_classifications"])
        for threshold, fp in zip(baseline["diagnostic_thresholds"], footprint):
            if threshold["source_value_at_least"] != fp["source_value_at_least"]:
                raise AssertionError("Point and footprint scenario cutoffs differ")
            writer.writerow([threshold["source_value_at_least"], threshold["building_count"],
                             threshold["percent_classified"], fp["known_hits"], baseline["unknown_buildings"]])
    save_json(ROOT / "results/run_provenance.json", {
        "config_sha256": digest(config_path),
        "python_version": sys.version,
        "source_interpretation_sha256": digest(interpretation_path),
        "input_sha256": {p.name: digest(p) for p in raw.iterdir() if p.is_file()},
        "code_sha256": {p.name: digest(p) for p in sorted((ROOT / "scripts").glob("*.py"))},
        "packages": {name: importlib.metadata.version(name) for name in ["numpy", "pyarrow", "rasterio", "shapely", "matplotlib"]},
        "building_inventory": "Reused local pinned extract; full logical-record digest checked.",
        "hazard": "Lossless publisher window; full global file not downloaded or checksummed.",
    })
    print(json.dumps(result, indent=2))
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=ROOT / "config/singapore.json")
    run(parser.parse_args().config)
