"""Guard against treating derived month counts as the raw signed SPEI index."""
from copy import deepcopy
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from audit_source import FILENAME, RESOURCE_ID, interpret_hdx
from exposure import publisher_policy


@pytest.fixture
def metadata():
    return {"success": True, "result": {
        "id": "30b85665-4c3d-4dc3-b543-3a567a3dea37",
        "resources": [{"id": RESOURCE_ID, "url": "https://example.org/" + FILENAME,
                       "description": "number of months; Index of -1.5 or lower for a return period of 100 years"}],
        "methodology_other": "6-month SPEI, projected bilinearly",
        "caveats": "This dataset should not be used for local or regional applications.",
    }}


def test_original_resource_establishes_months_and_retains_scale_caveat(metadata):
    result = interpret_hdx(metadata)
    assert result["unit"] == "modelled_months"
    assert result["upstream_spei_threshold"] == -1.5
    assert result["return_period_years"] == 100
    assert result["publisher_defined_building_impact_threshold"] is None
    assert any("discourages local" in s for s in result["interpretation_limits"])


@pytest.mark.parametrize("description", [
    "SPEI index; Index of -1.5 or lower for a return period of 100 years",
    "number of months; Index of -3.0 or lower for a return period of 100 years",
    "number of months; Index of -1.5 or lower for a return period of 500 years",
])
def test_wrong_quantity_severity_or_return_period_rejected(metadata, description):
    metadata["result"]["resources"][0]["description"] = description
    with pytest.raises(ValueError):
        interpret_hdx(metadata)


def test_duplicate_original_resource_rejected(metadata):
    metadata["result"]["resources"].append(deepcopy(metadata["result"]["resources"][0]))
    with pytest.raises(ValueError):
        interpret_hdx(metadata)


def test_semantic_fingerprint_ignores_access_counts_and_detects_method_edits(metadata):
    initial = interpret_hdx(metadata)["reviewed_semantic_fields_sha256"]
    metadata["result"]["pageviews_last_14_days"] = 999
    assert interpret_hdx(metadata)["reviewed_semantic_fields_sha256"] == initial
    metadata["result"]["methodology_other"] += "; changed source assumptions"
    assert interpret_hdx(metadata)["reviewed_semantic_fields_sha256"] != initial



@pytest.fixture
def publisher_config():
    return {"analysis_mode": "publisher_quantity_diagnostic_only", "local_indicator_enabled": False}


@pytest.mark.parametrize("key,value", [
    ("diagnostic_thresholds", [1, 2, 3]),
    ("selected_threshold_scenario", {"minimum_modelled_months": 1}),
    ("primary_threshold", None),
    ("threshold_status", "scenario"),
    ("primary_exposure", {"cutoff": 1}),
])
def test_publisher_mode_rejects_analyst_cutoffs(metadata, publisher_config, key, value):
    publisher_config[key] = value
    with pytest.raises(ValueError, match="does not accept analyst"):
        publisher_policy(publisher_config, interpret_hdx(metadata))


def test_publisher_mode_disables_local_indicator_and_probability(metadata, publisher_config):
    r = publisher_policy(publisher_config, interpret_hdx(metadata))
    assert r["publisher_parameters"]["upstream_spei_threshold"] == -1.5
    assert r["analyst_month_count_cutoff"] is None
    assert r["primary_exposed_buildings"] is None
    assert r["primary_exposure"] is None
    assert r["annual_building_impact_probability"] is None
    assert r["local_indicator_enabled"] is False
    assert "selected_threshold_scenario" not in r
    publisher_config["local_indicator_enabled"] = True
    with pytest.raises(ValueError, match="local indicator mode is disabled"):
        publisher_policy(publisher_config, interpret_hdx(metadata))


@pytest.mark.parametrize("field,value", [
    ("unit", "SPEI"), ("spei_accumulation_months", 1),
    ("upstream_spei_comparison", ">="), ("upstream_spei_threshold", -1),
    ("return_period_years", 50),
])
def test_publisher_mode_rejects_drifted_source_condition(metadata, publisher_config, field, value):
    source = interpret_hdx(metadata)
    source[field] = value
    with pytest.raises(ValueError, match="differs from the selected layer"):
        publisher_policy(publisher_config, source)
