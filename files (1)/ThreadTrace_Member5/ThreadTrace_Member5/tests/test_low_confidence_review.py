"""
TC-07 | Human review for low-confidence extraction.

Input    : problem_spinning_certificate_low_quality_scan.pdf (image-only, blurred, skewed scan).
Expected : (fixture) the PDF has NO embedded text, so extraction can only rely on OCR/vision.
           (integration) service marks the document as needing human review (confidence below
           the team's threshold). The threshold is unknown -> set it in api_contract.json.
"""
import pytest

from helpers import analyze_document_via_api, extract_pdf_text, manifest_doc

SCAN = "problem_spinning_certificate_low_quality_scan.pdf"


def test_tc07_scan_has_no_embedded_text():
    assert extract_pdf_text(SCAN) == ""
    assert manifest_doc(SCAN)["searchable_text"] is False


def test_tc07_clean_pdf_has_embedded_text_for_contrast():
    assert extract_pdf_text("spinning_certificate_valid.pdf") != ""


@pytest.mark.integration
def test_tc07_int_service_routes_scan_to_human_review():
    result = analyze_document_via_api(SCAN)
    assert result["needs_review"] is True or "LOW_CONFIDENCE_HUMAN_REVIEW" in result["findings"]
