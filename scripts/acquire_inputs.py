"""Acquire pinned Singapore inputs and a lossless window of the publisher TIFF."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import shutil
from urllib.request import Request, urlopen

import numpy as np
import pyarrow.compute as pc
import pyarrow.dataset as ds
import pyarrow.fs as fs
import pyarrow.parquet as pq
import rasterio
from rasterio.windows import Window

from exposure import ROOT, digest, save_json, deduplicate


def acquire(config_path, reuse_local=None):
    config = json.loads(Path(config_path).read_text())
    raw = ROOT / "data/raw"
    raw.mkdir(parents=True, exist_ok=True)
    for name, item in config["static_inputs"].items():
        target = raw / name
        if not target.exists():
            if reuse_local and (reuse_local / name).exists():
                shutil.copyfile(reuse_local / name, target)
            else:
                with urlopen(item["url"], timeout=60) as response, target.open("wb") as out:
                    shutil.copyfileobj(response, out)
        if digest(target) != item["sha256"]:
            raise ValueError(f"Pinned input mismatch: {name}")
    target = raw / "sgp_buildings_bbox.parquet"
    if not target.exists():
        if reuse_local and (reuse_local / target.name).exists():
            shutil.copyfile(reuse_local / target.name, target)
        else:
            paths = [u.removeprefix("s3://") for u in config["building_partition_s3_urls"]]
            dataset = ds.dataset(paths, filesystem=fs.S3FileSystem(anonymous=True, region="us-west-2"))
            xmin, ymin, xmax, ymax = config["query_bbox"]
            selection = ((pc.field("bbox", "xmin") < xmax) & (pc.field("bbox", "xmax") > xmin)
                         & (pc.field("bbox", "ymin") < ymax) & (pc.field("bbox", "ymax") > ymin))
            temp = target.with_suffix(".partial.parquet")
            with pq.ParquetWriter(temp, dataset.schema, compression="zstd") as writer:
                for batch in dataset.to_batches(filter=selection):
                    writer.write_batch(batch)
            temp.rename(target)
    _, inventory = deduplicate(pq.read_table(target))
    if inventory["logical_extract_sha256"] != config["expected_logical_extract_sha256"]:
        raise ValueError("Building records differ from the frozen inventory")
    source = config["hazard"]

    def head():
        with urlopen(Request(source["url"], method="HEAD"), timeout=60) as response:
            return {"etag": response.headers.get("ETag"),
                    "bytes": int(response.headers["Content-Length"])}

    identity = head()
    if identity != source["http_identity"]:
        raise ValueError("Publisher object identity changed; review before using new bytes")
    with rasterio.open(source["url"]) as src:
        if src.crs != rasterio.crs.CRS.from_epsg(4326):
            raise ValueError("Unexpected source CRS")
        x0, y0, x1, y1 = config["query_bbox"]
        w = rasterio.windows.from_bounds(x0, y0, x1, y1, src.transform)
        c0, r0 = max(0, int(np.floor(w.col_off)) - 2), max(0, int(np.floor(w.row_off)) - 2)
        c1 = min(src.width, int(np.ceil(w.col_off + w.width)) + 2)
        r1 = min(src.height, int(np.ceil(w.row_off + w.height)) + 2)
        window = Window(c0, r0, c1 - c0, r1 - r0)
        data = src.read(1, window=window)
        source_mask = src.read_masks(1, window=window)
        profile = dict(src.profile)
        profile.update(width=int(window.width), height=int(window.height),
                       transform=src.window_transform(window), compress="deflate",
                       tiled=False, blockxsize=int(window.width), blockysize=1)
        clip = raw / "drought_sgp_window.tif"
        with rasterio.open(clip, "w", **profile) as out:
            out.write(data, 1)
        metadata = {"url": source["url"], "http_identity": identity,
                    "retrieved_at": datetime.now(timezone.utc).isoformat(),
                    "full_source_sha256": None,
                    "full_source_sha256_reason": "Only a range-read window was acquired.",
                    "width": src.width, "height": src.height, "crs": src.crs.to_string(),
                    "transform": list(src.transform), "nodata": src.nodata,
                    "units": src.units, "descriptions": src.descriptions,
                    "scales": src.scales, "offsets": src.offsets,
                    "tags": src.tags(), "band_tags": src.tags(1),
                    "window_col_row_width_height": [c0, r0, c1 - c0, r1 - r0],
                    "clip_sha256": digest(clip), "resampling": "none",
                    "clip_pixels_equal_source_window": True,
                    "clip_mask_equals_source_window": True}
        with rasterio.open(clip) as check:
            assert np.array_equal(check.read(1), data, equal_nan=True)
            assert np.array_equal(check.read_masks(1), source_mask)
    if head() != identity:
        raise ValueError("Publisher object changed during acquisition")
    expected = source.get("expected_clip_sha256")
    if expected and metadata["clip_sha256"] != expected:
        raise ValueError("Source window differs from the frozen clip")
    save_json(ROOT / "results/source_acquisition.json", metadata)
    print(json.dumps({"inventory": inventory, "clip_sha256": metadata["clip_sha256"]}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=ROOT / "config/singapore.json")
    parser.add_argument("--reuse-local", type=Path)
    args = parser.parse_args()
    acquire(args.config, args.reuse_local)
