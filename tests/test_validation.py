"""
ThreadTrace AI - validation test scenarios (Member 5).

HOW TO READ THIS FILE
---------------------
The real extraction / compliance services are built by other team members and
no API contract exists yet, so NOTHING here calls a backend and no endpoint is
invented.

What these tests do:
  1. Read the REAL sample PDFs in sample_documents/ with pdfplumber and parse
     their printed "Label: value" lines.
  2. For "bad document" scenarios, take those real parsed values and change ONE
     field in memory (e.g. supplier ID, expiry date). This SIMULATES a faulty
     document; it is not output from an extraction service.
  3. Run `validate_document()` / `find_missing_documents()` below. They are a
     small REFERENCE implementation of the rules in data/requirements.json,
     used to prove that our sample data and rules are consistent and
     testable. They are NOT the team's compliance service.

When the compliance service exists, replace the reference functions with calls
to it (see the TODO notes) and keep the same scenarios.

Run:  pytest -v      (from the ThreadTrace_Member5 folder)
"""
import json
import re
from copy import deepcopy
from pathlib import Path

import pdfplumber
import pytest

ROOT = Path(__file__).resolve().parent.parent


def load_json(relative_path):
    with open(ROOT / relative_path, encoding="utf-8") as fh:
        return json.load(fh)


SUPPLIERS = load_json("data/suppliers.json")["suppliers"]
ORDER = load_json("data/orders.json")["orders"][0]
BATCHES = {b["batch_id"]: b for b in load_json("data/batches.json")["batches"]}
REQS = load_json("data/requirements.json")

DOC_FILES = {
    "CERTIFICATE": "sample_documents/certificate_01.pdf",
    "PRODUCTION_RECORD": "sample_documents/production_record_01.pdf",
    "TEST_REPORT": "sample_documents/test_report_01.pdf",
}

# PDF label -> field name
LABELS = {
    "Document Type": "document_type_text",
    "Document Number": "document_number",
    "Supplier ID": "supplier_id",
    "Order ID": "order_id",
    "Batch ID": "batch_id",
    "Issue Date": "issue_date",
    "Expiry Date": "expiry_date",
    "Output Quantity": "output_quantity",
    "Overall Result": "overall_result",
}


# --------------------------------------------------------------- PDF reading
def read_pdf_text(relative_path):
    with pdfplumber.open(ROOT / relative_path) as pdf:
        return "\n".join((p.extract_text() or "") for p in pdf.pages).strip()


def parse_quantity(text):
    """'3,000 pcs' -> (3000.0, 'pcs')"""
    m = re.match(r"^\s*([\d,]+(?:\.\d+)?)\s*([A-Za-z]+)\s*$", text)
    assert m, f"cannot parse quantity {text!r}"
    return float(m.group(1).replace(",", "")), m.group(2)


def extract_fields(doc_type):
    """Parse one sample PDF into a dict of fields (real PDF content)."""
    text = read_pdf_text(DOC_FILES[doc_type])
    fields = {"document_type": doc_type}
    for line in text.splitlines():
        m = re.match(r"^([A-Za-z ]+):\s*(.+)$", line.strip())
        if m and m.group(1).strip() in LABELS:
            fields[LABELS[m.group(1).strip()]] = m.group(2).strip()
    if "output_quantity" in fields:
        fields["output_quantity"] = parse_quantity(fields["output_quantity"])
    return fields


# ----------------------------------------- reference rules (NOT the real service)
def validate_document(fields, confidence=1.0):
    """
    Return a list of finding codes for one document (empty list = clean).
    Implements REQ-002 .. REQ-007 from data/requirements.json.
    TODO: replace with the real compliance service call once its contract is known.
    """
    findings = []
    batch = BATCHES.get(fields["batch_id"])
    if batch is None:                                              # REQ-004
        findings.append("BATCH_MISMATCH")
    else:
        if fields["supplier_id"] != batch["supplier_id"]:          # REQ-003
            findings.append("SUPPLIER_MISMATCH")
        if fields.get("expiry_date") and fields["expiry_date"] < batch["production_end_date"]:
            findings.append("EXPIRED_DOCUMENT")                    # REQ-002
        qty, unit = fields["output_quantity"]
        expected = batch["output"]["quantity"]
        tol = REQS["quantity_tolerance_percent"] / 100 * expected
        if unit != batch["output"]["unit"] or abs(qty - expected) > tol:
            findings.append("QUANTITY_MISMATCH")                   # REQ-005
    if fields["document_type"] == "TEST_REPORT" and fields.get("overall_result") != "PASS":
        findings.append("TEST_FAILED")                             # REQ-006
    if confidence < REQS["confidence_threshold"]:                  # REQ-007
        findings.append("LOW_CONFIDENCE_HUMAN_REVIEW")
    return findings


def find_missing_documents(submitted):
    """REQ-001: required documents with no matching submitted document."""
    have = {(d["supplier_id"], d["batch_id"], d["document_type"]) for d in submitted}
    return [r for r in REQS["required_documents"]
            if (r["supplier_id"], r["batch_id"], r["document_type"]) not in have]


@pytest.fixture
def docs():
    """Freshly parsed fields of the three real sample PDFs."""
    return {t: extract_fields(t) for t in DOC_FILES}


# ================================================================ TC-00 data
def test_tc00_ids_are_consistent_across_files():
    """Input: data/*.json. Expected: same order, supplier and batch IDs everywhere."""
    supplier_ids = {s["supplier_id"] for s in SUPPLIERS}
    assert supplier_ids == {"SUP-001", "SUP-002", "SUP-003"}
    assert ORDER["order_id"] == "ORDER-001"
    assert set(ORDER["supplier_ids"]) == supplier_ids
    assert set(ORDER["batch_chain"]) == set(BATCHES) and len(BATCHES) == 5
    assert ORDER["final_batch_id"] in BATCHES
    for b in BATCHES.values():
        assert b["order_id"] == "ORDER-001"
        assert b["supplier_id"] is None or b["supplier_id"] in supplier_ids
    for r in REQS["required_documents"]:
        assert BATCHES[r["batch_id"]]["supplier_id"] == r["supplier_id"]


def test_tc00_lineage_and_quantities():
    """REQ-008. Expected: chain is COT->YRN->WVN->DYE->GAR, mass never grows, final = order qty."""
    assert ORDER["batch_chain"] == ["BATCH-COT-001", "BATCH-YRN-001", "BATCH-WVN-001",
                                    "BATCH-DYE-001", "BATCH-GAR-001"]
    stages = [BATCHES[b]["stage"] for b in ORDER["batch_chain"]]
    assert stages == ["COTTON", "SPINNING", "WEAVING", "DYEING", "GARMENT"]
    for b in BATCHES.values():
        for inp in b["input_batches"]:
            assert inp["batch_id"] in BATCHES                      # no broken link
            assert inp["quantity"] <= BATCHES[inp["batch_id"]]["output"]["quantity"]
            if b["stage"] != "GARMENT":                            # kg -> kg stages only
                assert b["output"]["quantity"] <= inp["quantity"]
    final = BATCHES[ORDER["final_batch_id"]]["output"]
    assert final == {"quantity": ORDER["quantity"]["value"], "unit": ORDER["quantity"]["unit"]}


def test_tc00_pdfs_have_searchable_text_and_match_batch_documents():
    """Expected: each PDF has text, and its number is the one listed in batches.json."""
    listed = {d["document_type"]: d["document_number"]
              for b in BATCHES.values() for d in b["documents"]}
    for doc_type in DOC_FILES:
        assert len(read_pdf_text(DOC_FILES[doc_type])) > 100
        assert extract_fields(doc_type)["document_number"] == listed[doc_type]
        assert extract_fields(doc_type)["document_type_text"] == REQS["document_types"][doc_type]


# ================================================================ TC-01 valid
@pytest.mark.parametrize("doc_type", list(DOC_FILES))
def test_tc01_valid_document_has_no_findings(doc_type, docs):
    """Input: the real sample PDF. Expected: no findings."""
    assert validate_document(docs[doc_type]) == []


# ============================================================== TC-02 missing
def test_tc02_missing_document_is_detected(docs):
    """Input: submission WITHOUT the garment production record. Expected: it is reported missing."""
    submitted = [docs["CERTIFICATE"], docs["TEST_REPORT"]]
    missing = find_missing_documents(submitted)
    assert missing == [{"supplier_id": "SUP-003", "batch_id": "BATCH-GAR-001",
                        "document_type": "PRODUCTION_RECORD"}]


def test_tc02_complete_submission_has_nothing_missing(docs):
    assert find_missing_documents(list(docs.values())) == []


# ============================================================== TC-03 expired
def test_tc03_expired_certificate_is_detected(docs):
    """Input: certificate_01 with expiry changed to 2026-02-28 (before production end 2026-08-24)."""
    bad = deepcopy(docs["CERTIFICATE"])
    bad["expiry_date"] = "2026-02-28"
    assert validate_document(bad) == ["EXPIRED_DOCUMENT"]


# ====================================================== TC-04 supplier mismatch
def test_tc04_supplier_mismatch_is_detected(docs):
    """Input: production_record_01 with supplier SUP-002 instead of SUP-003."""
    bad = deepcopy(docs["PRODUCTION_RECORD"])
    bad["supplier_id"] = "SUP-002"
    assert validate_document(bad) == ["SUPPLIER_MISMATCH"]


# ========================================================== TC-05 batch mismatch
def test_tc05_batch_mismatch_is_detected(docs):
    """Input: certificate_01 with batch BATCH-YRN-009 (does not exist)."""
    bad = deepcopy(docs["CERTIFICATE"])
    bad["batch_id"] = "BATCH-YRN-009"
    assert validate_document(bad) == ["BATCH_MISMATCH"]


# ======================================================== TC-06 quantity mismatch
def test_tc06_quantity_mismatch_is_detected(docs):
    """Input: production_record_01 with 2,400 pcs instead of 3,000 pcs."""
    bad = deepcopy(docs["PRODUCTION_RECORD"])
    bad["output_quantity"] = (2400.0, "pcs")
    assert validate_document(bad) == ["QUANTITY_MISMATCH"]


def test_tc06_wrong_unit_is_detected(docs):
    bad = deepcopy(docs["PRODUCTION_RECORD"])
    bad["output_quantity"] = (3000.0, "kg")
    assert validate_document(bad) == ["QUANTITY_MISMATCH"]


# ================================================= TC-07 low confidence -> human
@pytest.mark.parametrize("confidence, needs_review", [(0.95, False), (0.75, False), (0.60, True), (0.10, True)])
def test_tc07_low_confidence_goes_to_human_review(docs, confidence, needs_review):
    """
    Input: valid certificate with an ASSUMED extraction confidence score.
    Expected: below the provisional threshold (0.75) -> LOW_CONFIDENCE_HUMAN_REVIEW.
    Real confidence scores come from the extraction service (not available yet).
    """
    findings = validate_document(docs["CERTIFICATE"], confidence=confidence)
    assert ("LOW_CONFIDENCE_HUMAN_REVIEW" in findings) is needs_review


# ================================================================ TC-08 lab test
def test_tc08_failed_lab_test_is_detected(docs):
    """Input: test_report_01 with Overall Result changed to FAIL."""
    bad = deepcopy(docs["TEST_REPORT"])
    bad["overall_result"] = "FAIL"
    assert validate_document(bad) == ["TEST_FAILED"]
