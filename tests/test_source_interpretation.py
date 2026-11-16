"""Guard against treating derived month counts as the raw signed SPEI index."""
from copy import deepcopy
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from audit_source import FILENAME, RESOURCE_ID, interpret_hdx
from exposure import indicator_summary, month_threshold_matches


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


def test_month_screen_includes_cutoff_keeps_zero_and_excludes_impossible_counts():
    values = np.array([0, .5, 1, 2, -1.5, np.nan, 99])
    reasons = np.array(["valid"] * 6 + ["outside_raster"])
    result = month_threshold_matches(values, reasons, 1)
    assert result["matched_buildings"] == 2
    assert result["classified_buildings"] == 4
    assert result["unknown_buildings"] == 3
    assert result["matched_percent_classified"] == 50
    assert result["unknown_reasons"]["invalid_modelled_month_count"] == 2
    assert result["mapped_share_lower_percent"] == pytest.approx(100 * 2 / 7)
    assert result["mapped_share_upper_percent"] == pytest.approx(100 * 5 / 7)


def test_semantic_fingerprint_ignores_access_counts_and_detects_method_edits(metadata):
    initial = interpret_hdx(metadata)["reviewed_semantic_fields_sha256"]
    metadata["result"]["pageviews_last_14_days"] = 999
    assert interpret_hdx(metadata)["reviewed_semantic_fields_sha256"] == initial
    metadata["result"]["methodology_other"] += "; changed source assumptions"
    assert interpret_hdx(metadata)["reviewed_semantic_fields_sha256"] != initial


@pytest.mark.parametrize("cutoff", [0, -1.5, np.nan, np.inf])
def test_signed_spei_or_invalid_month_cutoff_rejected(cutoff):
    with pytest.raises(ValueError):
        month_threshold_matches(np.array([]), np.array([]), cutoff)


def test_full_scenario_match_is_not_a_primary_exposure_or_probability():
    result = indicator_summary(np.array([2.735, 2.778, 2.899]), np.array(["valid"] * 3), 1)
    assert result["selected_threshold_scenario"]["matched_buildings"] == 3
    assert result["selected_threshold_scenario"]["matched_percent_classified"] == 100
    assert result["primary_exposed_buildings"] is None
    assert result["primary_exposure"] is None
    assert result["annual_building_impact_probability"] is None


def test_stricter_scenario_zero_does_not_claim_zero_primary_risk():
    result = indicator_summary(np.array([2.735, 2.899]), np.array(["valid", "valid"]), 3)
    assert result["selected_threshold_scenario"]["matched_buildings"] == 0
    assert result["primary_exposed_buildings"] is None
    assert result["annual_building_impact_probability"] is None
