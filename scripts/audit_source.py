"""Resolve the RP100 raster quantity from the original publisher's HDX record."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
from urllib.request import Request, urlopen

from exposure import ROOT, digest, save_json

HDX_API = "https://data.humdata.org/api/3/action/package_show?id=global-drought-hazard"
WORLD_BANK = "https://datacatalog.worldbank.org/search/dataset/0067121/global-drought-hazard-based-on-spei"
FILENAME = "global-drought-spei-1.5-return-period-100-years.tif"
RESOURCE_ID = "6744572e-d5d1-4033-9d64-c87dc565586a"


def interpret_hdx(payload):
    """Require an exact resource and quantity; do not infer units from magnitudes."""
    if not payload.get("success"):
        raise ValueError("Unsuccessful HDX metadata response")
    dataset = payload["result"]
    if dataset.get("id") != "30b85665-4c3d-4dc3-b543-3a567a3dea37":
        raise ValueError("Unexpected HDX dataset identity")
    matches = [r for r in dataset["resources"] if r["id"] == RESOURCE_ID]
    if len(matches) != 1:
        raise ValueError("Selected original resource is missing or ambiguous")
    resource = matches[0]
    if resource["url"].split("/")[-1] != FILENAME:
        raise ValueError("Resource filename changed")
    description = resource.get("description", "")
    if "number of months" not in description:
        raise ValueError("Publisher does not establish a month-count quantity")
    match = re.search(r"Index of (-?\d+(?:\.\d+)?) or lower for a return period of (\d+) years", description)
    if not match or (float(match[1]), int(match[2])) != (-1.5, 100):
        raise ValueError("SPEI threshold or return period differs from the selected layer")
    method = dataset.get("methodology_other", "")
    if "6-month SPEI" not in method or "bilinearly" not in method:
        raise ValueError("Accumulation period or delivered-grid lineage needs review")
    caveats = dataset.get("caveats", "")
    if "should not be used for local or regional applications" not in caveats:
        raise ValueError("Publisher applicability wording changed; inspect the new record")
    semantic_fields = {"resource_id": resource["id"], "resource_url": resource["url"],
                       "resource_description": description, "methodology": method,
                       "caveats": caveats, "dataset_date": dataset.get("dataset_date"),
                       "publisher": dataset.get("dataset_source"), "license": dataset.get("license_id")}
    return {
        "schema_version": 1,
        "publisher": "Institute for International Law of Peace and Armed Conflict (IFHV)",
        "authors": ["Daniel Weller", "Holger Mann"],
        "dataset_citation_year": 2022,
        "hdx_api": HDX_API, "hdx_page": "https://data.humdata.org/dataset/global-drought-hazard",
        "hdx_dataset_id": dataset["id"], "hdx_resource_id": RESOURCE_ID,
        "resource_url": resource["url"], "filename": FILENAME,
        "reviewed_semantic_fields_sha256": hashlib.sha256(json.dumps(semantic_fields, sort_keys=True).encode()).hexdigest(),
        "worldbank_catalogue": WORLD_BANK,
        "quantity": "Publisher-described modelled number of months with six-month SPEI at or below -1.5, at a 100-year return period",
        "unit": "modelled_months", "spei_accumulation_months": 6,
        "upstream_spei_comparison": "<=", "upstream_spei_threshold": -1.5,
        "return_period_years": 100, "source_period": "1902-01/2018-12",
        "resource_as_of": "2019-09-30", "planned_updates": False,
        "native_support_degrees_approx": 0.5,
        "published_grid_degrees_approx": 0.008333333,
        "publisher_resampling": "bilinear",
        "encoding_basis": "Use unscaled TIFF values in the publisher-declared month unit; no additional transform is documented. This is metadata-supported interpretation, not independent reconstruction of the upstream model.",
        "evidence_fields": [
            f"result.resources[id={RESOURCE_ID}].description",
            "result.methodology_other", "result.caveats",
        ],
        "publisher_defined_building_impact_threshold": None,
        "binary_screening_rule": {
            "operator": ">=", "minimum_modelled_months": 1.0,
            "status": "analyst_selected_for_private_research_review",
            "rationale": "Screen mapped buildings where the RP100 return-level surface reaches at least one modelled month of source-defined severe-or-worse drought. One month is an explicit minimum monthly-count criterion; it is not a source-calibrated building-damage threshold.",
        },
        "interpretation_limits": [
            "The source month count is not the raw SPEI index, a probability, or a country risk score.",
            "The metadata does not establish consecutive months, the number of months over the next century, or a dated future climate scenario; none is assumed.",
            "A fractional value is a continuous model/resampling output, not an observed fractional drought month.",
            "The original publisher discourages local or regional applications and limits intended use to global screening; this small-country exercise is an exploratory overlay outside that recommended application scale.",
            "Spatial co-location cannot establish building damage, water-service disruption or physical-stock completeness.",
        ],
    }


def audit(fetch=False):
    evidence = ROOT / "data/evidence"
    evidence.mkdir(parents=True, exist_ok=True)
    if fetch:
        for name, url in [("hdx_package.json", HDX_API), ("worldbank_catalogue.html", WORLD_BANK)]:
            with urlopen(Request(url, headers={"User-Agent": "drought-exposure-research/0.2"}), timeout=60) as response:
                (evidence / name).write_bytes(response.read())
    payload = json.loads((evidence / "hdx_package.json").read_text())
    interpretation = interpret_hdx(payload)
    html = (evidence / "worldbank_catalogue.html").read_text()
    match = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', html)
    if not match:
        raise ValueError("World Bank embedded metadata unavailable")
    dataset = json.loads(match[1])["props"]["pageProps"]["dataset"]
    resources = [r for r in dataset["Resources"] if r["url"].split("/")[-1] == FILENAME]
    if dataset["dataset_unique_id"] != "0067121" or len(resources) != 1:
        raise ValueError("World Bank layer identity mismatch")
    save_json(ROOT / "sources/source_interpretation.json", interpretation)
    binary_files = [evidence / f"{name}_tiff_metadata_bytes.bin" for name in ["hdx", "worldbank"]]
    binary_match = None
    if all(p.exists() for p in binary_files):
        binary_match = {"byte_range_inclusive": [173042, 173520],
                        "both_ranges_identical": binary_files[0].read_bytes() == binary_files[1].read_bytes(),
                        "range_sha256": [digest(p) for p in binary_files],
                        "scope": "GDAL metadata, NoData and adjoining GeoTIFF fields only; not a full-file or full-pixel equality check"}
        if not binary_match["both_ranges_identical"]:
            raise ValueError("Original and World Bank TIFF metadata bytes differ")
    save_json(ROOT / "results/source_audit.json", {
        "audited_at": datetime.now(timezone.utc).isoformat(),
        "raw_snapshot_sha256": {p.name: digest(p) for p in [evidence / "hdx_package.json", evidence / "worldbank_catalogue.html"]},
        "interpretation_sha256": digest(ROOT / "sources/source_interpretation.json"),
        "source_evidence_status": "original_publisher_resource_metadata_supported",
        "worldbank_filename_matches_original_resource": True,
        "binary_metadata_comparison": binary_match,
        "tiff_band_unit_metadata": None,
        "unresolved": ["No building-impact calibration or universal month-count cutoff is supplied.",
                       "Consecutive/annual month-count semantics and the upstream model implementation are not independently reconstructed."],
    })
    print(json.dumps({"unit": interpretation["unit"], "rule": interpretation["binary_screening_rule"],
                      "interpretation_sha256": digest(ROOT / "sources/source_interpretation.json")}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fetch", action="store_true", help="Refresh public metadata before auditing")
    audit(parser.parse_args().fetch)
