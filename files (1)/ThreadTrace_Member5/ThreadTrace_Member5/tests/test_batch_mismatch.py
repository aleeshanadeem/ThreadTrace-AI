"""
TC-05 | Incorrect batch ID detection.

Input    : problem_spinning_certificate_batch_mismatch.pdf (prints BATCH-YRN-009).
Expected : (fixture) BATCH-YRN-009 does not exist in data/batches.json while the real SUP-001
           batch is BATCH-YRN-001.
           (integration) service reports BATCH_MISMATCH.
"""
import pytest

from helpers import analyze_document_via_api, batch_by_id, load_batches, parsed_certificate, reference_batch_exists

BAD = "problem_spinning_certificate_batch_mismatch.pdf"


def test_tc05_batch_mismatch_fixture_references_unknown_batch():
    parsed = parsed_certificate(BAD)
    assert parsed["supplier_id"] == "SUP-001"
    assert parsed["batch_id"] == "BATCH-YRN-009"
    assert not reference_batch_exists(parsed)


def test_tc05_real_batch_for_supplier_is_different():
    sup1_batches = [b["batch_id"] for b in load_batches()["batches"] if b["supplier_id"] == "SUP-001"]
    assert sup1_batches == ["BATCH-YRN-001"]
    assert batch_by_id("BATCH-YRN-009") is None


@pytest.mark.integration
def test_tc05_int_service_reports_batch_mismatch():
    assert "BATCH_MISMATCH" in analyze_document_via_api(BAD)["findings"]
