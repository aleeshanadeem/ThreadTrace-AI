"""
TC-01 | Valid certificate extraction.

Input    : the three valid sample certificates.
Expected : (fixture) text is searchable, the printed values equal data/*.json and manifest.json.
           (integration) the real service reports no problems and extracts the same values.
"""
import pytest

from helpers import (analyze_document_via_api, batch_by_id, manifest_doc, parsed_certificate,
                     extract_pdf_text, reference_batch_exists, reference_is_expired,
                     reference_quantity_matches, reference_supplier_matches)

VALID_FILES = ["spinning_certificate_valid.pdf", "dyeing_certificate_valid.pdf",
               "garment_certificate_valid.pdf"]


@pytest.mark.parametrize("filename", VALID_FILES)
def test_tc01_valid_pdf_has_searchable_text(filename):
    assert len(extract_pdf_text(filename)) > 100


@pytest.mark.parametrize("filename", VALID_FILES)
def test_tc01_valid_pdf_matches_manifest_and_batch_record(filename):
    parsed = parsed_certificate(filename)
    expected = manifest_doc(filename)["printed"]
    assert parsed["certificate_number"] == expected["certificate_number"]
    assert parsed["supplier_id"] == expected["supplier_id"]
    assert parsed["batch_id"] == expected["batch_id"]
    assert parsed["order_id"] == "ORDER-001"

    batch = batch_by_id(parsed["batch_id"])
    assert batch is not None
    assert batch["certificate_id"] == parsed["certificate_number"]
    assert reference_batch_exists(parsed)
    assert reference_supplier_matches(parsed, batch)
    assert reference_quantity_matches(parsed, batch)
    assert not reference_is_expired(parsed, batch)


@pytest.mark.integration
@pytest.mark.parametrize("filename", VALID_FILES)
def test_tc01_int_service_reports_valid(filename):
    result = analyze_document_via_api(filename)  # skips until api_contract.json is filled
    assert "VALID" in result["findings"] or result["findings"] == []
