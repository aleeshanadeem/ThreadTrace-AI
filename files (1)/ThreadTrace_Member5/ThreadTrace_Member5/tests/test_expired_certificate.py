"""
TC-03 | Expired certificate detection.

Input    : problem_dyeing_certificate_expired.pdf (CERT-DYE-2025-0099, expiry 2026-02-28).
Expected : (fixture) expiry is before BATCH-FAB-001 production end (2026-09-12); the valid
           dyeing certificate is not expired.
           (integration) service reports EXPIRED_CERTIFICATE.
"""
import pytest

from helpers import analyze_document_via_api, batch_by_id, parsed_certificate, reference_is_expired

BAD = "problem_dyeing_certificate_expired.pdf"


def test_tc03_expired_certificate_fixture_is_expired():
    parsed = parsed_certificate(BAD)
    assert parsed["supplier_id"] == "SUP-002" and parsed["batch_id"] == "BATCH-FAB-001"
    assert reference_is_expired(parsed, batch_by_id("BATCH-FAB-001"))


def test_tc03_valid_dyeing_certificate_is_not_expired():
    parsed = parsed_certificate("dyeing_certificate_valid.pdf")
    assert not reference_is_expired(parsed, batch_by_id("BATCH-FAB-001"))


@pytest.mark.integration
def test_tc03_int_service_reports_expired():
    assert "EXPIRED_CERTIFICATE" in analyze_document_via_api(BAD)["findings"]
