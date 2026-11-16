"""Prepare a local source-quantity map from verified frozen Singapore inputs."""
from collections import Counter
import gzip
import json
from pathlib import Path
import shutil
import struct
from uuid import UUID

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
import rasterio
import shapely
from shapely.geometry import shape, mapping, box

from exposure import (ROOT, deduplicate, digest, publisher_policy, sample_points,
                      valid_month_samples, save_json)

POINT = struct.Struct('<16sdddii')
SITE = ROOT / 'data/atlas/site'
CACHE = ROOT / 'data/atlas/cache'


def write_asset(name, content):
    body = content if isinstance(content, bytes) else json.dumps(content, separators=(',', ':'), allow_nan=False).encode()
    path = SITE / 'assets' / name
    path.write_bytes(body)
    path.with_name(path.name + '.gz').write_bytes(gzip.compress(body, mtime=0))
    return {'sha256': digest(path), 'bytes': len(body)}


def prepare():
    config = json.loads((ROOT / 'config/singapore.json').read_text())
    interpretation_path = ROOT / 'sources/source_interpretation.json'
    if digest(interpretation_path) != config['source_interpretation_sha256']:
        raise ValueError('Source interpretation changed')
    policy = publisher_policy(config, json.loads(interpretation_path.read_text()))
    for name, item in config['static_inputs'].items():
        if digest(ROOT / 'data/raw' / name) != item['sha256']:
            raise ValueError(f'Input changed: {name}')
    if digest(ROOT / 'data/raw/drought_sgp_window.tif') != config['hazard']['expected_clip_sha256']:
        raise ValueError('Frozen hazard window changed')
    table, accounting = deduplicate(pq.read_table(ROOT / 'data/raw/sgp_buildings_bbox.parquet'))
    if accounting['logical_extract_sha256'] != config['expected_logical_extract_sha256']:
        raise ValueError('Building extract changed')
    all_geometries = shapely.from_wkb(table['geometry'].combine_chunks().to_numpy(zero_copy_only=False))
    if not (shapely.is_valid(all_geometries) & ~shapely.is_empty(all_geometries)).all():
        raise ValueError('Invalid building geometry')
    boundary_json = json.loads((ROOT / 'data/raw/sgp_boundary.geojson').read_text())
    boundary = shapely.union_all([shape(f['geometry']) for f in boundary_json['features']])
    all_points = shapely.point_on_surface(all_geometries)
    inside = shapely.covers(boundary, all_points)
    selected = table.filter(pa.array(inside))
    points = all_points[inside]
    assignments = pq.read_table(ROOT / 'data/derived/sgp_assignments.parquet')
    if selected['id'].to_pylist() != assignments['id'].to_pylist():
        raise ValueError('Map inventory does not match frozen assignments')
    acquisition = json.loads((ROOT / 'results/source_acquisition.json').read_text())
    origin = acquisition['window_col_row_width_height']
    with rasterio.open(ROOT / 'data/raw/drought_sgp_window.tif') as ds:
        values, reasons, rr, cc = sample_points(ds, points)
        values, reasons = valid_month_samples(values, reasons)
        if not np.array_equal(values, assignments['modelled_drought_months'].to_numpy(), equal_nan=True):
            raise ValueError('Map values do not match audited samples')
        if reasons.tolist() != assignments['classification_status'].to_pylist():
            raise ValueError('Map missingness differs from audited samples')
        rows, cols = rr + origin[1], cc + origin[0]
        hits = Counter(zip(rows.tolist(), cols.tolist()))
        arr = ds.read(1, masked=True)
        features = []
        for row in range(ds.height):
            for col in range(ds.width):
                west, north = ds.transform * (col, row)
                east, south = ds.transform * (col + 1, row + 1)
                clipped = shapely.intersection(box(west, south, east, north), boundary)
                if clipped.is_empty or clipped.area <= 0:
                    continue
                valid = not np.ma.is_masked(arr[row, col]) and np.isfinite(arr.data[row, col]) and arr.data[row, col] >= 0
                r, c = row + origin[1], col + origin[0]
                features.append({'type': 'Feature', 'id': len(features), 'properties': {
                    'row': r, 'col': c, 'v': float(arr.data[row, col]) if valid else None,
                    'valid': bool(valid), 'samples': hits.get((r, c), 0),
                    'bounds': [west, south, east, north]}, 'geometry': mapping(clipped)})
    SITE.mkdir(parents=True, exist_ok=True)
    (SITE / 'assets').mkdir(exist_ok=True)
    CACHE.mkdir(parents=True, exist_ok=True)
    for path in (ROOT / 'atlas/src').iterdir():
        if path.is_file():
            shutil.copyfile(path, SITE / path.name)
    shutil.copytree(ROOT / 'atlas/vendor', SITE / 'vendor', dirs_exist_ok=True)
    raw_points = bytearray()
    xy = shapely.get_coordinates(points)
    for uid, (x, y), value, row, col in zip(selected['id'].to_pylist(), xy, values, rows, cols):
        raw_points.extend(POINT.pack(UUID(uid).bytes, x, y, value, int(row), int(col)))
    assets = {'points.bin': write_asset('points.bin', bytes(raw_points)),
              'cells.geojson': write_asset('cells.geojson', {'type': 'FeatureCollection', 'features': features}),
              'boundary.geojson': write_asset('boundary.geojson', boundary_json)}
    result = json.loads((ROOT / 'results/singapore_results.json').read_text())
    metadata = {'title': 'Singapore Drought Atlas', 'release': config['overture_release'],
                'count': len(points), 'record_bytes': POINT.size,
                'bounds': list(boundary.bounds), 'summary': result['baseline_point_on_surface'],
                'policy': policy, 'cells': len(features), 'source': result['source_interpretation'],
                'sample_value_range': [float(np.nanmin(values)), float(np.nanmax(values))],
                'cell_value_range': [min(f['properties']['v'] for f in features if f['properties']['valid']),
                                     max(f['properties']['v'] for f in features if f['properties']['valid'])],
                'hazard_sha256': config['hazard']['expected_clip_sha256'],
                'logical_extract_sha256': config['expected_logical_extract_sha256'],
                'boundary': config['study_boundary'],
                'display_qualification': 'Continuous colours only; no month-count exposure cutoff. Delivered cells are clipped to the selected land boundary for display, without changing source values. Singapore view is a computational diagnostic, not a local hazard assessment.'}
    write_asset('metadata.json', metadata)
    pq.write_table(selected, CACHE / 'buildings.parquet', compression='zstd')
    save_json(ROOT / 'results/atlas/build_audit.json', {
        'status': 'prepared', 'mapped_buildings': len(points), 'all_values_match_audited_assignments': True,
        'all_ids_match_audited_assignments': True, 'point_record_bytes': POINT.size,
        'displayed_delivered_cells': len(features), 'assets': assets,
        'primary_exposure': None, 'local_indicator_enabled': False,
        'source_result_sha256': digest(ROOT / 'results/singapore_results.json'),
        'source_config_sha256': digest(ROOT / 'config/singapore.json'),
        'preparation_code_sha256': digest(__file__),
        'point_format': 'little endian: UUID16, lon float64, lat float64, modelled months float64, original row int32, original col int32',
        'display_note': metadata['display_qualification']})
    print(f'Prepared {len(points):,} exact building samples and {len(features):,} delivered land-clipped cells in {SITE}')


if __name__ == '__main__':
    prepare()
