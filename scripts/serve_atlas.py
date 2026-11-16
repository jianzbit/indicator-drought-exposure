"""Serve the Singapore drought computation map on loopback; no exposure API."""
import argparse
import gzip
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import math
import mimetypes
from pathlib import Path
import re
import shutil
import tempfile
from urllib.parse import parse_qs, urlsplit

import pyarrow.parquet as pq
import shapely

from exposure import ROOT
from prepare_atlas import SITE, CACHE


def parse_bbox(raw):
    bounds = list(map(float, raw.split(',')))
    if len(bounds) != 4 or not all(math.isfinite(v) for v in bounds):
        raise ValueError('Expected four finite bounds')
    w, s, e, n = bounds
    if not (-180 <= w < e <= 180 and -90 <= s < n <= 90):
        raise ValueError('Invalid geographic bounds')
    return bounds


class BuildingStore:
    def __init__(self):
        self.table = pq.read_table(CACHE / 'buildings.parquet')
        self.geometry = shapely.from_wkb(self.table['geometry'].combine_chunks().to_numpy(zero_copy_only=False))
        self.tree = shapely.STRtree(self.geometry)
        self.points = shapely.point_on_surface(self.geometry)
        self.assignments = pq.read_table(ROOT / 'data/derived/sgp_assignments.parquet')
        if self.table['id'].to_pylist() != self.assignments['id'].to_pylist():
            raise ValueError('Prepare atlas again: cached inventory changed')

    def record(self, index):
        if not 0 <= index < self.table.num_rows:
            raise ValueError('Unknown building index')
        original = self.table.slice(index, 1).to_pylist()[0]
        value = self.assignments.slice(index, 1).to_pylist()[0]
        months = value['modelled_drought_months']
        return {'kind': 'building', 'id': original['id'], 'n': index,
                'coordinates': list(self.points[index].coords[0]),
                'modelled_drought_months': months if months is not None and math.isfinite(months) and months >= 0 else None,
                'source_raster_row': value['source_raster_row'], 'source_raster_col': value['source_raster_col'],
                'classification_status': value['classification_status'], 'sources': original['sources'],
                'release': '2026-10-21.0', 'point_method': 'point_on_surface on full polygon',
                'spei_accumulation_months': 6, 'upstream_spei_condition': '<= -1.5', 'return_period_years': 100,
                'primary_exposure': None, 'annual_building_impact_probability': None,
                'qualification': 'Source-value computational inspection only. Publisher discourages local/regional applications; no local hazard, damage or exposure classification.'}

    def footprints(self, bounds, limit=12000):
        indices = self.tree.query(shapely.box(*bounds), predicate='intersects')
        if len(indices) > limit:
            return {'type': 'FeatureCollection', 'features': [], 'too_large': True,
                    'intersecting_records': len(indices), 'limit': limit}
        features = []
        months = self.assignments['modelled_drought_months'].to_numpy()
        for i in sorted(indices.tolist()):
            features.append({'type': 'Feature', 'id': i, 'properties': {'n': i, 'v': float(months[i]) if math.isfinite(months[i]) else None},
                             'geometry': shapely.geometry.mapping(self.geometry[i])})
        return {'type': 'FeatureCollection', 'features': features, 'too_large': False,
                'intersecting_records': len(indices), 'sampling': 'none; complete intersecting selected-frame footprints'}


def handler_for(store, site=SITE):
    class Handler(SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(site), **kwargs)

        def payload(self, value, content_type='application/json', cache=False):
            body = value if isinstance(value, bytes) else json.dumps(value, separators=(',', ':'), allow_nan=False).encode()
            zipped = 'gzip' in self.headers.get('Accept-Encoding', '') and len(body) > 1024
            if zipped:
                body = gzip.compress(body, compresslevel=3, mtime=0)
            self.send_response(200)
            self.send_header('Content-Type', content_type)
            self.send_header('Content-Length', str(len(body)))
            self.send_header('Cache-Control', 'private, max-age=3600' if cache else 'no-store')
            self.send_header('Vary', 'Accept-Encoding')
            if zipped:
                self.send_header('Content-Encoding', 'gzip')
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            url = urlsplit(self.path)
            try:
                if url.path == '/api/health':
                    return self.payload({'status': 'ready', 'records': store.table.num_rows,
                                         'local_indicator_enabled': False, 'primary_exposure': None})
                if url.path == '/api/buildings':
                    bounds = parse_bbox(parse_qs(url.query)['bbox'][0])
                    return self.payload(store.footprints(bounds))
                record = re.fullmatch(r'/api/record/(\d+)', url.path)
                if record:
                    return self.payload(store.record(int(record[1])))
                if url.path.startswith('/api/'):
                    return self.send_error(404)
                path = Path(self.translate_path(url.path)).resolve()
                if not path.is_relative_to(Path(site).resolve()):
                    return self.send_error(403)
                if path.is_file() and path.with_name(path.name + '.gz').exists() and 'gzip' in self.headers.get('Accept-Encoding', ''):
                    body = path.with_name(path.name + '.gz').read_bytes()
                    self.send_response(200)
                    self.send_header('Content-Type', mimetypes.guess_type(path.name)[0] or 'application/octet-stream')
                    self.send_header('Content-Encoding', 'gzip')
                    self.send_header('Content-Length', str(len(body)))
                    self.send_header('Cache-Control', 'private, max-age=3600')
                    self.send_header('Vary', 'Accept-Encoding')
                    self.end_headers()
                    return self.wfile.write(body)
                return super().do_GET()
            except (ValueError, KeyError, TypeError, IndexError) as error:
                self.send_error(400, str(error))
            except (BrokenPipeError, ConnectionResetError):
                pass

    return Handler


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=8789)
    args = parser.parse_args()
    store = BuildingStore()
    # Keep serving independent of Documents/iCloud on-demand file eviction.
    runtime = Path(tempfile.mkdtemp(prefix='singapore-drought-atlas-'))
    shutil.copytree(SITE, runtime / 'site')
    server = ThreadingHTTPServer(('127.0.0.1', args.port), handler_for(store, runtime / 'site'))
    print(f'Singapore Drought Atlas: http://127.0.0.1:{args.port}/', flush=True)
    try:
        server.serve_forever()
    finally:
        server.server_close()
        shutil.rmtree(runtime, ignore_errors=True)
