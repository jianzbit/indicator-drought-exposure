"""Adversarial checks for missingness, boundaries, identity and area contact."""
from pathlib import Path
import sys
from uuid import UUID

import numpy as np
import pyarrow as pa
import pytest
import rasterio
from rasterio.io import MemoryFile
from rasterio.transform import from_origin
import shapely

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from exposure import deduplicate, footprint_sensitivity, sample_points, summarize


@pytest.fixture
def raster():
    with MemoryFile() as memory:
        with memory.open(driver="GTiff", height=2, width=3, count=1, dtype="float32",
                         crs="EPSG:4326", transform=from_origin(0, 2, 1, 1), nodata=-9999) as d:
            d.write(np.array([[0, 2, -9999], [1, np.nan, np.inf]], dtype="float32"), 1)
            yield d


def test_zero_nodata_nonfinite_and_outer_edges(raster):
    pts = shapely.points([[.5, 1.5], [1.5, 1.5], [2.5, 1.5], [1.5, .5], [2.5, .5], [3, 1], [1, 0]])
    values, reasons, _, _ = sample_points(raster, pts)
    assert values[:2].tolist() == [0, 2]
    assert reasons.tolist() == ["valid", "valid", "nodata_or_nonfinite", "nodata_or_nonfinite", "nodata_or_nonfinite", "outside_raster", "outside_raster"]
    s = summarize(values, reasons, [0, 1, 2])
    assert s["classified_buildings"] == 2
    assert s["diagnostic_thresholds"][0]["building_count"] == 2
    assert s["diagnostic_thresholds"][2]["percent_classified"] == 50
    assert s["diagnostic_thresholds"][2]["mapped_share_upper_percent"] == 100 * 6 / 7


def test_missing_denominator_stays_null():
    s = summarize(np.array([np.nan]), np.array(["unknown"]), [1])
    assert s["diagnostic_thresholds"][0]["percent_classified"] is None
    assert summarize(np.array([]), np.array([]), [1])["coverage_percent"] is None


@pytest.mark.parametrize("thresholds", [[np.nan], [np.inf], [1, 1]])
def test_invalid_thresholds_rejected(thresholds):
    with pytest.raises(ValueError):
        summarize(np.array([]), np.array([]), thresholds)


def test_footprint_touch_does_not_count(raster):
    gs = np.array([shapely.box(0, 1, 1, 2), shapely.box(.9, 1, 1.1, 2), shapely.box(2, 1, 3, 2)])
    result = footprint_sensitivity(raster, gs, [2])[0]
    assert result["known_hits"] == 1
    assert result["unknown_without_known_hit"] == 1


def test_duplicate_identity_and_conflicts():
    key = str(UUID(int=1))
    table = pa.table({"id": [key, key], "geometry": [b"a", b"a"]})
    retained, accounting = deduplicate(table)
    assert retained.num_rows == 1
    assert accounting["identical_repeated_rows"] == 1
    with pytest.raises(ValueError, match="Conflicting"):
        deduplicate(pa.table({"id": [key, key], "geometry": [b"a", b"b"]}))
    with pytest.raises(ValueError):
        deduplicate(pa.table({"id": [None], "geometry": [b"a"]}))


def test_negative_month_count_cell_remains_unknown_for_footprints(raster):
    data = raster.read(1)
    data[0, 0] = -1
    raster.write(data, 1)
    result = footprint_sensitivity(raster, np.array([shapely.box(0, 1, 1, 2)]), [1])[0]
    assert result["known_hits"] == 0
    assert result["unknown_without_known_hit"] == 1


def test_point_on_surface_respects_concave_polygon():
    polygon = shapely.Polygon([(0,0), (3,0), (3,3), (2,3), (2,1), (1,1), (1,3), (0,3)])
    assert not shapely.covers(polygon, shapely.centroid(polygon))
    assert shapely.covers(polygon, shapely.point_on_surface(polygon))
