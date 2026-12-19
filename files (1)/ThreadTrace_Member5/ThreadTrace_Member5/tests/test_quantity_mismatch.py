"""
TC-06 | Production quantity mismatch detection.

Input    : problem_garment_certificate_quantity_mismatch.pdf (prints 2,400 pcs for BATCH-GAR-001).
Expected : (fixture) 2,400 pcs differs from the batch record and ORDER-001 (3,000 pcs).
           (integration) service reports QUANTITY_MISMATCH.
"""
import pytest

from helpers import (analyze_document_via_api, batch_by_id, load_orders, parse_quantity,
                     parsed_certificate, reference_quantity_matches)

BAD = "problem_garment_certificate_quantity_mismatch.pdf"


def test_tc06_quantity_mismatch_fixture_is_mismatched():
    parsed = parsed_certificate(BAD)
    batch = batch_by_id(parsed["batch_id"])
    qty, unit = parse_quantity(parsed["output_quantity"])
    assert (qty, unit) == (2400.0, "pcs")
    assert batch["output"]["quantity"] == 3000
    assert load_orders()["orders"][0]["quantity"]["value"] == 3000
    assert not reference_quantity_matches(parsed, batch)


def test_tc06_valid_certificates_quantities_match_batch_records():
    for fn in ("spinning_certificate_valid.pdf", "dyeing_certificate_valid.pdf",
               "garment_certificate_valid.pdf"):
        parsed = parsed_certificate(fn)
        assert reference_quantity_matches(parsed, batch_by_id(parsed["batch_id"])), fn


@pytest.mark.integration
def test_tc06_int_service_reports_quantity_mismatch():
    assert "QUANTITY_MISMATCH" in analyze_document_via_api(BAD)["findings"]
