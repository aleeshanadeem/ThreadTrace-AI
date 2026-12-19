"""
TC-02 | Missing certificate detection.

Input    : submission set SCN-MISSING (spinning + dyeing certificates only; SUP-003's garment
           certificate for BATCH-GAR-001 was never uploaded).
Expected : (fixture) exactly one required certificate is uncovered: SUP-003 / BATCH-GAR-001.
           (integration) the compliance service reports MISSING_CERTIFICATE for it.
"""
import pytest

from helpers import load_manifest, reference_missing_certificates


def _scenario(scenario_id):
    return next(s for s in load_manifest()["submission_scenarios"] if s["scenario_id"] == scenario_id)


def test_tc02_complete_submission_has_nothing_missing():
    assert reference_missing_certificates(_scenario("SCN-ALL-VALID")["files"]) == []


def test_tc02_missing_garment_certificate_is_identified():
    scenario = _scenario("SCN-MISSING")
    missing = reference_missing_certificates(scenario["files"])
    assert len(missing) == 1
    assert missing[0]["supplier_id"] == scenario["expected_missing"]["supplier_id"] == "SUP-003"
    assert missing[0]["batch_id"] == scenario["expected_missing"]["batch_id"] == "BATCH-GAR-001"


@pytest.mark.integration
def test_tc02_int_service_reports_missing_certificate():
    """Needs a service operation that evaluates a WHOLE order's evidence, not a single PDF.
    Not available in api_contract.json yet -> skipped. Add the operation once it exists."""
    pytest.skip("Order-level evidence check operation is not defined in the API contract yet.")
