"""Check continuous source samples, unknown states, identity and geometry."""
from pathlib import Path
import sys
from uuid import UUID

import numpy as np
import pyarrow as pa
import pytest
from rasterio.io import MemoryFile
from rasterio.transform import from_origin
import shapely

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from exposure import deduplicate, sample_points, summarize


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
    s = summarize(values, reasons)
    assert s["classified_buildings"] == 2
    assert s["unknown_buildings"] == 5
    assert s["source_value_quantiles_classified"]["median"] == 1
    assert "diagnostic_thresholds" not in s


def test_missing_denominator_stays_null():
    s = summarize(np.array([np.nan]), np.array(["unknown"]))
    assert s["source_value_quantiles_classified"] is None
    assert s["coverage_percent"] == 0
    assert summarize(np.array([]), np.array([]))["coverage_percent"] is None


def test_negative_and_nonfinite_months_are_unknown_but_zero_is_valid():
    s = summarize(np.array([0, 2.75, -1.5, np.nan, np.inf]), np.array(["valid"] * 5))
    assert s["classified_buildings"] == 2
    assert s["unknown_buildings"] == 3
    assert s["source_value_quantiles_classified"]["min"] == 0
    assert s["source_value_quantiles_classified"]["max"] == 2.75
    assert s["unknown_reasons"]["invalid_modelled_month_count"] == 3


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


def test_point_on_surface_respects_concave_polygon():
    polygon = shapely.Polygon([(0,0), (3,0), (3,3), (2,3), (2,1), (1,1), (1,3), (0,3)])
    assert not shapely.covers(polygon, shapely.centroid(polygon))
    assert shapely.covers(polygon, shapely.point_on_surface(polygon))
