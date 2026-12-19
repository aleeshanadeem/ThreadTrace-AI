"""
TC-04 | Incorrect supplier ID detection.

Input    : problem_garment_certificate_supplier_mismatch.pdf (prints SUP-002 for BATCH-GAR-001).
Expected : (fixture) printed supplier differs from the batch's real supplier SUP-003.
           (integration) service reports SUPPLIER_MISMATCH.
"""
import pytest

from helpers import analyze_document_via_api, batch_by_id, parsed_certificate, reference_supplier_matches

BAD = "problem_garment_certificate_supplier_mismatch.pdf"


def test_tc04_supplier_mismatch_fixture_is_mismatched():
    parsed = parsed_certificate(BAD)
    batch = batch_by_id(parsed["batch_id"])
    assert parsed["supplier_id"] == "SUP-002"
    assert batch["supplier_id"] == "SUP-003"
    assert not reference_supplier_matches(parsed, batch)


def test_tc04_valid_garment_certificate_supplier_matches():
    parsed = parsed_certificate("garment_certificate_valid.pdf")
    assert reference_supplier_matches(parsed, batch_by_id(parsed["batch_id"]))


@pytest.mark.integration
def test_tc04_int_service_reports_supplier_mismatch():
    assert "SUPPLIER_MISMATCH" in analyze_document_via_api(BAD)["findings"]
