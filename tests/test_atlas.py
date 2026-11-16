"""Prevent incomplete viewport geometry and misleading feature inspection."""
from pathlib import Path
import sys
from uuid import UUID
import io
import json
from types import SimpleNamespace

import numpy as np
import pyarrow as pa
import pytest
import shapely

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from prepare_atlas import POINT
from serve_atlas import BuildingStore, parse_bbox, handler_for


@pytest.fixture
def store():
    s = BuildingStore.__new__(BuildingStore)
    s.geometry = np.array([shapely.box(0, 0, 2, 2), shapely.box(3, 3, 4, 4)])
    s.points = shapely.point_on_surface(s.geometry)
    s.tree = shapely.STRtree(s.geometry)
    s.table = pa.table({'id': [str(UUID(int=1)), str(UUID(int=2))],
                        'sources': [[{'dataset': 'source A'}], [{'dataset': 'source B'}]]})
    s.assignments = pa.table({'modelled_drought_months': [2.735041379928589, float('nan')],
                              'source_raster_row': [10, 20], 'source_raster_col': [30, 40],
                              'classification_status': ['valid', 'nodata_or_nonfinite']})
    return s


@pytest.mark.parametrize('raw', ['nan,0,1,1', '0,0,inf,1', '0,0,0,1', '2,0,1,1', '-181,0,1,1', '0,0,1', '0,0,1,91'])
def test_invalid_viewport_rejected(raw):
    with pytest.raises(ValueError):
        parse_bbox(raw)


def test_viewport_returns_complete_original_polygon_without_area_clipping(store):
    r = store.footprints([.5, .5, .6, .6])
    assert len(r['features']) == 1
    g = shapely.geometry.shape(r['features'][0]['geometry'])
    assert g.equals(store.geometry[0])
    assert r['features'][0]['properties']['v'] == 2.735041379928589


def test_large_viewport_is_explicitly_refused_instead_of_sampled(store):
    r = store.footprints([-1, -1, 5, 5], limit=1)
    assert r['too_large'] is True and r['intersecting_records'] == 2
    assert r['features'] == []


def test_building_record_has_exact_source_value_and_no_exposure_class(store):
    r = store.record(0)
    assert r['id'] == str(UUID(int=1))
    assert r['coordinates'] == [1, 1]
    assert r['modelled_drought_months'] == 2.735041379928589
    assert r['source_raster_row'] == 10 and r['source_raster_col'] == 30
    assert r['primary_exposure'] is None
    assert r['annual_building_impact_probability'] is None
    assert r['sources'][0]['dataset'] == 'source A'
    assert 'exposure_class' not in r
    assert store.record(1)['modelled_drought_months'] is None
    with pytest.raises(ValueError):
        store.record(2)


def test_binary_display_payload_retains_full_precision_and_source_identity():
    uid = UUID(int=42)
    record = (uid.bytes, 103.851234567, 1.286987654, 2.735041379928589, 10000, 20000)
    assert POINT.size == 48
    assert POINT.unpack(POINT.pack(*record)) == record


def test_actual_http_health_request_preserves_publisher_only_policy(store):
    class Connection:
        def __init__(self):
            self.output = bytearray()

        def makefile(self, mode, *args):
            return io.BytesIO(b'GET /api/health HTTP/1.0\r\nHost: localhost\r\n\r\n')

        def sendall(self, data):
            self.output.extend(data)

    conn = Connection()
    handler_for(store)(conn, ('127.0.0.1', 99), SimpleNamespace(server_name='localhost', server_port=8789))
    headers, body = bytes(conn.output).split(b'\r\n\r\n', 1)
    assert headers.startswith(b'HTTP/1.0 200')
    payload = json.loads(body)
    assert payload['records'] == 2
    assert payload['local_indicator_enabled'] is False
    assert payload['primary_exposure'] is None
