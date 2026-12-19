"""
ThreadTrace AI - validation test scenarios (Member 5).
SIMULATED hackathon MVP data. Nothing here is an official legal or regulatory compliance check.

HOW TO READ THIS FILE
---------------------
The real extraction / compliance services are built by other team members and no
API contract exists yet, so NOTHING here calls a backend and no endpoint is invented.

What these tests do:
  1. Read the REAL sample PDFs in sample_documents/ with pdfplumber and parse their
     printed "Label: value" lines.
  2. For "bad document" scenarios, take those real parsed values and change ONE field
     in memory (e.g. supplier ID, expiry date). This SIMULATES a faulty document;
     it is not output from an extraction service.
  3. Run the reference functions below (validate_document, find_missing_documents,
     validate_lineage, decide). They implement the rules in data/requirements.json
     so we can prove the mock data and rules are consistent and testable.
     They are NOT the team's compliance service.

When the services exist, replace the reference functions with calls to them and keep
the scenarios.   Run:  pytest -v   (from the ThreadTrace_Member5 folder)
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


SUPPLIER_LIST = load_json("data/suppliers.json")["suppliers"]
SUPPLIERS = {s["supplier_id"]: s for s in SUPPLIER_LIST}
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
    "Supplier Name": "supplier_name",
    "Order ID": "order_id",
    "Batch ID": "batch_id",
    "Issue Date": "issue_date",
    "Expiry Date": "expiry_date",
    "Production Start Date": "production_start_date",
    "Production End Date": "production_end_date",
    "Material": "material",
    "Product": "product",
    "Input Batch ID": "input_batch_id",
    "Input Quantity": "input_quantity",
    "Output Quantity": "output_quantity",
    "Overall Result": "overall_result",
}
QUANTITY_FIELDS = ("input_quantity", "output_quantity")

# Finding codes the reference logic can emit (must equal requirements.json)
LOGIC_FINDING_CODES = {
    "MISSING_DOCUMENT", "EXPIRED_DOCUMENT", "SUPPLIER_MISMATCH", "BATCH_MISMATCH",
    "QUANTITY_MISMATCH", "TEST_FAILED", "LOW_CONFIDENCE_HUMAN_REVIEW", "LINEAGE_BROKEN",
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
    for key in QUANTITY_FIELDS:
        if key in fields:
            fields[key] = parse_quantity(fields[key])
    return fields


# ----------------------------------------- reference rules (NOT the real service)
def validate_document(fields, confidence=1.0):
    """
    Finding codes for one document (empty list = clean). Implements REQ-002..REQ-007.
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


def validate_lineage(batches, order):
    """
    REQ-008: ['LINEAGE_BROKEN'] if the chain is broken, else [].
    Broken = chain batch missing, a non-raw batch without inputs, an input that does not exist,
    belongs to another order, is not the previous batch in the chain, or exceeds what that
    batch produced.
    """
    chain = order["batch_chain"]
    for position, batch_id in enumerate(chain):
        batch = batches.get(batch_id)
        if batch is None:
            return ["LINEAGE_BROKEN"]
        if position == 0:
            continue
        if not batch["input_batches"]:
            return ["LINEAGE_BROKEN"]
        for inp in batch["input_batches"]:
            source = batches.get(inp["batch_id"])
            if (source is None or source["order_id"] != batch["order_id"]
                    or inp["batch_id"] != chain[position - 1]
                    or inp["quantity"] > source["output"]["quantity"]):
                return ["LINEAGE_BROKEN"]
    return []


def decide(findings):
    """
    PROVISIONAL decision rule (confirm with the compliance-service owner):
      no findings                      -> PASS
      low confidence present           -> HUMAN_REVIEW  (extracted values are unreliable; never an automatic reject)
      any other finding                -> FAIL
    """
    if not findings:
        return "PASS"
    if "LOW_CONFIDENCE_HUMAN_REVIEW" in findings:
        return "HUMAN_REVIEW"
    return "FAIL"


@pytest.fixture
def docs():
    """Freshly parsed fields of the three real sample PDFs."""
    return {t: extract_fields(t) for t in DOC_FILES}


# ================================================== TC-00 mock-data consistency
def test_tc00_ids_are_consistent_across_files():
    """Input: data/*.json. Expected: same order, supplier and batch IDs everywhere."""
    assert set(SUPPLIERS) == {"SUP-001", "SUP-002", "SUP-003"}
    assert ORDER["order_id"] == "ORDER-001"
    assert set(ORDER["supplier_ids"]) == set(SUPPLIERS)
    assert set(ORDER["batch_chain"]) == set(BATCHES) and len(BATCHES) == 5
    assert ORDER["final_batch_id"] in BATCHES
    for b in BATCHES.values():
        assert b["order_id"] == "ORDER-001"
        assert b["supplier_id"] is None or b["supplier_id"] in SUPPLIERS
    for r in REQS["required_documents"]:
        assert BATCHES[r["batch_id"]]["supplier_id"] == r["supplier_id"]
    assert "BATCH-FAB-001" not in json.dumps([ORDER, list(BATCHES), REQS])   # retired ID


def test_tc00_chain_stages_and_quantities():
    """Expected: COT->YRN->WVN->DYE->GAR, mass never grows, final output = order quantity."""
    assert ORDER["batch_chain"] == ["BATCH-COT-001", "BATCH-YRN-001", "BATCH-WVN-001",
                                    "BATCH-DYE-001", "BATCH-GAR-001"]
    assert [BATCHES[b]["stage"] for b in ORDER["batch_chain"]] == \
        ["COTTON", "SPINNING", "WEAVING", "DYEING", "GARMENT"]
    for b in BATCHES.values():
        for inp in b["input_batches"]:
            assert inp["quantity"] <= BATCHES[inp["batch_id"]]["output"]["quantity"]
            if b["stage"] != "GARMENT":                            # kg -> kg stages only
                assert b["output"]["quantity"] <= inp["quantity"]
    final = BATCHES[ORDER["final_batch_id"]]["output"]
    assert final == {"quantity": ORDER["quantity"]["value"], "unit": ORDER["quantity"]["unit"]}


def test_tc00_unused_output_explains_every_quantity_gap():
    """900 kg dyed fabric vs 850 kg garment input: the 50 kg gap is recorded as leftover/process loss."""
    for batch_id, batch in BATCHES.items():
        consumed = sum(inp["quantity"] for b in BATCHES.values() for inp in b["input_batches"]
                       if inp["batch_id"] == batch_id)
        if batch["stage"] == "GARMENT":
            continue                                               # shipped, not consumed
        unused = batch.get("unused_output", {"quantity": 0})["quantity"]
        assert batch["output"]["quantity"] - consumed == unused, batch_id
    dye = BATCHES["BATCH-DYE-001"]
    assert dye["output"]["quantity"] == 900
    assert BATCHES["BATCH-GAR-001"]["input_batches"][0]["quantity"] == 850
    assert dye["unused_output"]["quantity"] == 50 and "leftover" in dye["unused_output"]["note"]


def test_tc00_supplier_responsibilities_match_batches():
    """SUP-001 is a composite spinning+weaving mill (provisional); every batch stage has a responsible supplier."""
    assert SUPPLIERS["SUP-001"]["responsible_batch_stages"] == ["SPINNING", "WEAVING"]
    assert "provisional" in SUPPLIERS["SUP-001"]["responsibility_note"].lower()
    for batch in BATCHES.values():
        if batch["supplier_id"]:
            sup = SUPPLIERS[batch["supplier_id"]]
            assert batch["stage"] in sup["responsible_batch_stages"]
            assert batch["batch_id"] in sup["responsible_batches"]
    for sup in SUPPLIER_LIST:                                      # reverse direction
        for batch_id in sup["responsible_batches"]:
            assert BATCHES[batch_id]["supplier_id"] == sup["supplier_id"]


def test_tc00_product_description_is_consistent():
    """Order and garment batch both describe a woven cotton shirt (not a T-shirt)."""
    description = ORDER["product"]["description"]
    assert description == BATCHES["BATCH-GAR-001"]["material"]
    assert "woven" in description.lower() and "t-shirt" not in description.lower()
    assert extract_fields("PRODUCTION_RECORD")["product"] == description


def test_tc00_requirements_align_with_data_and_logic():
    """Finding codes, document types and provisional values line up with data and validation logic."""
    assert {r["finding_code"] for r in REQS["requirements"]} == LOGIC_FINDING_CODES
    ids = [r["requirement_id"] for r in REQS["requirements"]]
    assert ids == sorted(set(ids)) and len(ids) == 8
    doc_types = set(REQS["document_types"])
    assert doc_types == set(DOC_FILES)
    assert {r["document_type"] for r in REQS["required_documents"]} <= doc_types
    assert {d["document_type"] for b in BATCHES.values() for d in b["documents"]} <= doc_types
    assert REQS["confidence_threshold"] == 0.75 and REQS["quantity_tolerance_percent"] == 0
    assert set(REQS["_meta"]["provisional_values"]) == {"confidence_threshold", "quantity_tolerance_percent"}
    low = next(r for r in REQS["requirements"] if r["finding_code"] == "LOW_CONFIDENCE_HUMAN_REVIEW")
    assert "human review" in low["description"].lower() and "not an automatic rejection" in low["description"].lower()
    assert "not an official" in REQS["_meta"]["disclaimer"].lower()


# ============================================ TC-10 PDFs match the JSON records
@pytest.mark.parametrize("doc_type", list(DOC_FILES))
def test_tc10_pdf_matches_json_records(doc_type, docs):
    """Each real PDF must agree with orders/suppliers/batches JSON on IDs, names, quantities and dates."""
    f = docs[doc_type]
    assert len(read_pdf_text(DOC_FILES[doc_type])) > 100                      # searchable text
    assert f["document_type_text"] == REQS["document_types"][doc_type]
    batch = BATCHES[f["batch_id"]]
    listed = {d["document_type"]: d for d in batch["documents"]}[doc_type]
    assert f["document_number"] == listed["document_number"]
    assert DOC_FILES[doc_type] == listed["file"]
    assert f["order_id"] == ORDER["order_id"] == batch["order_id"]
    assert f["supplier_id"] == batch["supplier_id"]
    assert f["supplier_name"] == SUPPLIERS[f["supplier_id"]]["name"]
    assert f["output_quantity"] == (float(batch["output"]["quantity"]), batch["output"]["unit"])
    assert {"supplier_id": f["supplier_id"], "batch_id": f["batch_id"],
            "document_type": doc_type} in REQS["required_documents"]
    assert f["issue_date"] >= batch["production_end_date"]                    # issued after production ended
    if "expiry_date" in f:
        assert f["expiry_date"] > f["issue_date"]
    if "input_batch_id" in f:
        inp = batch["input_batches"][0]
        assert (f["input_batch_id"], f["input_quantity"]) == (inp["batch_id"], (float(inp["quantity"]), inp["unit"]))


def test_tc10_type_specific_fields(docs):
    cert, rec, rep = docs["CERTIFICATE"], docs["PRODUCTION_RECORD"], docs["TEST_REPORT"]
    assert cert["material"] == BATCHES["BATCH-YRN-001"]["material"] and "expiry_date" in cert
    assert (rec["production_start_date"], rec["production_end_date"]) == (
        BATCHES["BATCH-GAR-001"]["production_start_date"], BATCHES["BATCH-GAR-001"]["production_end_date"])
    assert rep["material"] == BATCHES["BATCH-DYE-001"]["material"]
    assert rep["overall_result"] == "PASS" and "expiry_date" in rep


# ======================================================== TC-01 valid document/batch
@pytest.mark.parametrize("doc_type", list(DOC_FILES))
def test_tc01_valid_document_has_no_findings(doc_type, docs):
    """Input: the real sample PDF. Expected: no findings."""
    assert validate_document(docs[doc_type]) == []


def test_tc01_valid_order_passes_end_to_end(docs):
    """All 3 required documents present, each valid, lineage intact -> PASS."""
    submitted = list(docs.values())
    findings = find_missing_documents(submitted) and ["MISSING_DOCUMENT"] or []
    for d in submitted:
        findings += validate_document(d)
    findings += validate_lineage(BATCHES, ORDER)
    assert findings == [] and decide(findings) == "PASS"


# ============================================================== TC-02 missing
def test_tc02_missing_document_is_detected(docs):
    """Input: submission WITHOUT the garment production record. Expected: reported missing."""
    missing = find_missing_documents([docs["CERTIFICATE"], docs["TEST_REPORT"]])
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


def test_tc03_expired_test_report_is_detected(docs):
    bad = deepcopy(docs["TEST_REPORT"])
    bad["expiry_date"] = "2026-01-01"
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
    Input: valid certificate with an ASSUMED extraction confidence (real scores come from the
    extraction service). Expected: below the provisional 0.75 -> human review, NOT rejection.
    """
    findings = validate_document(docs["CERTIFICATE"], confidence=confidence)
    assert ("LOW_CONFIDENCE_HUMAN_REVIEW" in findings) is needs_review
    assert decide(findings) == ("HUMAN_REVIEW" if needs_review else "PASS")


def test_tc07_low_confidence_is_never_an_automatic_reject(docs):
    """Even when a hard error is also present, unreliable extraction goes to a human instead of FAIL."""
    bad = deepcopy(docs["PRODUCTION_RECORD"])
    bad["supplier_id"] = "SUP-002"
    assert decide(validate_document(bad)) == "FAIL"                           # confident + wrong -> FAIL
    assert decide(validate_document(bad, confidence=0.3)) == "HUMAN_REVIEW"   # not confident -> human


# ================================================================ TC-08 lab test
def test_tc08_failed_lab_test_is_detected(docs):
    """Input: test_report_01 with Overall Result changed to FAIL."""
    bad = deepcopy(docs["TEST_REPORT"])
    bad["overall_result"] = "FAIL"
    findings = validate_document(bad)
    assert findings == ["TEST_FAILED"] and decide(findings) == "FAIL"


# ============================================================ TC-09 broken lineage
def _drop_weaving(b):          del b["BATCH-WVN-001"]
def _unknown_input(b):         b["BATCH-DYE-001"]["input_batches"][0]["batch_id"] = "BATCH-WVN-009"
def _no_inputs(b):             b["BATCH-DYE-001"]["input_batches"] = []
def _too_much_input(b):        b["BATCH-GAR-001"]["input_batches"][0]["quantity"] = 950   # dye only made 900
def _other_order(b):           b["BATCH-WVN-001"]["order_id"] = "ORDER-002"
def _skipped_stage(b):         b["BATCH-GAR-001"]["input_batches"][0]["batch_id"] = "BATCH-WVN-001"


def test_tc09_intact_lineage_is_valid():
    assert validate_lineage(BATCHES, ORDER) == []


@pytest.mark.parametrize("break_it", [_drop_weaving, _unknown_input, _no_inputs,
                                      _too_much_input, _other_order, _skipped_stage])
def test_tc09_broken_lineage_is_detected(break_it):
    """Input: a copy of batches.json with one lineage link broken. Expected: LINEAGE_BROKEN."""
    broken = deepcopy(BATCHES)
    break_it(broken)
    findings = validate_lineage(broken, ORDER)
    assert findings == ["LINEAGE_BROKEN"] and decide(findings) == "FAIL"
