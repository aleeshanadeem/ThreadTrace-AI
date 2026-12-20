"""Compliance agent for ThreadTrace AI.

Simulated validation for the hackathon MVP. It is not official legal or
regulatory certification.

Input 1: Member 1 output (agents/document_agent.py -> process_document),
         one dict per document, values in doc["fields"][name]["value"].
Input 2: Member 2 output (agents/traceability_agent.py -> trace_order),
         optional. Without it, lineage is checked directly from batches.json.

Main entry points:
    run_compliance(documents, order_id, traceability)  -> result dict
    evaluate_order(pdf_paths, order_id)                -> PDFs in, result out
"""
import json
import re
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from services.evidence_matcher import (  # noqa: E402
    build_type_codes,
    get_field_value,
    match_documents,
    normalize_type,
)

# Severity per finding code. The checklist itself comes from requirements.json.
SEVERITY = {
    "MISSING_DOCUMENT": "high",
    "EXPIRED_DOCUMENT": "high",
    "SUPPLIER_MISMATCH": "high",
    "BATCH_MISMATCH": "high",
    "QUANTITY_MISMATCH": "medium",
    "TEST_FAILED": "high",
    "LOW_CONFIDENCE_HUMAN_REVIEW": "review",
    "LINEAGE_BROKEN": "high",
}


def _field(value, numeric=None, unit=None, confidence=0.95):
    if value is None:
        return {"value": None, "confidence": 0.0, "source_pages": []}
    field = {"value": value, "confidence": confidence, "source_pages": [1]}
    if numeric is not None:
        field["numeric_value"] = numeric
        field["unit"] = unit
    return field


# Demo input in the exact shape of Member 1's output (the three mock PDFs).
SAMPLE_DOCUMENTS = [
    {
        "file_name": "certificate_01.pdf",
        "document_type": "CERTIFICATE",
        "document_type_confidence": 0.95,
        "total_pages": 1,
        "extraction_status": "SUCCESS",
        "fields": {
            "supplier_id": _field("SUP-001"),
            "batch_id": _field("BATCH-YRN-001"),
            "expiry_date": _field("2027-08-25"),
            "output_quantity": _field("950 kg", 950, "kg"),
            "overall_result": _field(None),
        },
    },
    {
        "file_name": "test_report_01.pdf",
        "document_type": "TEST_REPORT",
        "document_type_confidence": 0.95,
        "total_pages": 1,
        "extraction_status": "SUCCESS",
        "fields": {
            "supplier_id": _field("SUP-002"),
            "batch_id": _field("BATCH-DYE-001"),
            "expiry_date": _field("2027-09-24"),
            "output_quantity": _field("900 kg", 900, "kg"),
            "overall_result": _field("PASS"),
        },
    },
    {
        "file_name": "production_record_01.pdf",
        "document_type": "PRODUCTION_RECORD",
        "document_type_confidence": 0.95,
        "total_pages": 1,
        "extraction_status": "SUCCESS",
        "fields": {
            "supplier_id": _field("SUP-003"),
            "batch_id": _field("BATCH-GAR-001"),
            "expiry_date": _field(None),
            "output_quantity": _field("3,000 pcs", 3000, "pcs"),
            "overall_result": _field(None),
        },
    },
]


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def to_number(value):
    """Turn 950, '950 kg' or '1,000 kg' into a number. None if unreadable."""
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    match = re.search(r"-?\d[\d,]*\.?\d*", str(value))
    if not match:
        return None
    return float(match.group().replace(",", ""))


def to_date(value):
    try:
        return datetime.strptime(str(value).strip(), "%Y-%m-%d").date()
    except ValueError:
        return None


def normalize_document(doc, type_codes):
    """Keep only what the checks need. Never invents values."""
    fields = doc.get("fields")
    return {
        "file_name": doc.get("file_name") or doc.get("filename"),
        "document_type": normalize_type(doc.get("document_type"), type_codes),
        "document_type_confidence": to_number(doc.get("document_type_confidence")),
        "extraction_status": doc.get("extraction_status"),
        "fields": fields if isinstance(fields, dict) else {},
    }


def field_conf(d, name):
    f = d["fields"].get(name)
    if not isinstance(f, dict):
        return None
    return to_number(f.get("confidence"))


def quantity_of(d):
    f = d["fields"].get("output_quantity")
    if not isinstance(f, dict):
        return None, None
    number = f.get("numeric_value")
    number = to_number(number) if number is not None else to_number(f.get("value"))
    return number, f.get("unit")


class FindingList:
    def __init__(self, req_ids):
        self.req_ids = req_ids
        self.items = []

    def add(self, code, message, document=None, batch_id=None):
        self.items.append({
            "requirement_id": self.req_ids.get(code),
            "finding_code": code,
            "severity": SEVERITY[code],
            "message": message,
            "document": document,
            "batch_id": batch_id,
        })

    def review(self, message, document=None, batch_id=None):
        self.add("LOW_CONFIDENCE_HUMAN_REVIEW", message, document, batch_id)


def check_required(docs, required, type_codes, out):
    """REQ-001: every required document must be submitted."""
    result = match_documents(docs, required, type_codes)
    for r in result["missing"]:
        msg = "Missing " + r["document_type"] + " for " + r["batch_id"]
        msg += " (supplier " + r["supplier_id"] + ")"
        out.add("MISSING_DOCUMENT", msg, None, r["batch_id"])


def run_checks(d, batches, tolerance, threshold, out, uncertain):
    """REQ-002 to REQ-006. Values below the confidence threshold are not
    judged, they go to human review (REQ-007)."""
    name = d["file_name"]

    def reliable(field):
        value = get_field_value(d, field)
        conf = field_conf(d, field)
        if value is None:
            uncertain.append(field + " not extracted")
            return None
        if conf is None or conf < threshold:
            uncertain.append(field + " confidence " + str(conf))
            return None
        return value

    status = d["extraction_status"]
    if status is not None and status != "SUCCESS":
        uncertain.append("extraction status " + str(status))
    type_conf = d["document_type_confidence"]
    if d["document_type"] is None:
        uncertain.append("document type not identified")
    elif type_conf is not None and type_conf < threshold:
        uncertain.append("document type confidence " + str(type_conf))

    batch_id = reliable("batch_id")
    if batch_id is None:
        return None

    batch = batches.get(batch_id)
    if batch is None:  # REQ-004
        msg = "Batch ID " + str(batch_id) + " does not exist in batches.json"
        out.add("BATCH_MISMATCH", msg, name, batch_id)
        return batch_id

    supplier = reliable("supplier_id")  # REQ-003
    if supplier is not None and supplier != batch.get("supplier_id"):
        msg = "Supplier " + str(supplier) + " does not match batch supplier "
        msg += str(batch.get("supplier_id"))
        out.add("SUPPLIER_MISMATCH", msg, name, batch_id)

    if get_field_value(d, "expiry_date") is not None:  # REQ-002
        expiry_text = reliable("expiry_date")
        if expiry_text is not None:
            expiry = to_date(expiry_text)
            end = to_date(batch.get("production_end_date"))
            if expiry is None or end is None:
                uncertain.append("expiry date unreadable: " + str(expiry_text))
            elif expiry < end:
                msg = "Expiry " + str(expiry) + " is before production end "
                msg += str(end)
                out.add("EXPIRED_DOCUMENT", msg, name, batch_id)

    quantity, unit = quantity_of(d)  # REQ-005
    conf = field_conf(d, "output_quantity")
    if quantity is None:
        uncertain.append("output_quantity not extracted")
    elif conf is None or conf < threshold:
        uncertain.append("output_quantity confidence " + str(conf))
    else:
        expected = to_number(batch.get("output", {}).get("quantity"))
        batch_unit = batch.get("output", {}).get("unit")
        if unit and batch_unit and str(unit).lower() != str(batch_unit).lower():
            msg = "Quantity unit " + str(unit) + " does not match batch unit "
            msg += str(batch_unit)
            out.add("QUANTITY_MISMATCH", msg, name, batch_id)
        elif expected is not None:
            if abs(quantity - expected) > expected * tolerance / 100:
                msg = "Document quantity " + str(quantity)
                msg += " does not match batch output " + str(expected)
                out.add("QUANTITY_MISMATCH", msg, name, batch_id)

    if d["document_type"] == "TEST_REPORT":  # REQ-006
        result = reliable("overall_result")
        if result is not None and str(result).strip().upper() != "PASS":
            msg = "Overall Result is " + str(result)
            out.add("TEST_FAILED", msg, name, batch_id)
    return batch_id


def check_document(d, batches, tolerance, threshold, out):
    uncertain = []
    batch_id = run_checks(d, batches, tolerance, threshold, out, uncertain)
    if uncertain:  # REQ-007
        msg = "Human review needed: " + "; ".join(uncertain)
        out.review(msg, d["file_name"], batch_id)


def check_lineage(order_id, batches, traceability, out):
    """REQ-008. Uses Member 2's output when given, else batches.json."""
    if traceability is not None:
        validation = traceability.get("validation") or {}
        issues = list(validation.get("issues") or [])
        status = validation.get("validation_status")
        if status is None:
            status = traceability.get("traceability_status")
        for issue in issues:
            text = issue.get("message") if isinstance(issue, dict) else None
            out.add("LINEAGE_BROKEN", text or str(issue))
        if not issues and status is not None:
            if not str(status).upper().startswith("VALID"):
                out.add("LINEAGE_BROKEN", "Traceability status is " + str(status))
        return

    for batch in batches.values():
        if batch.get("order_id") != order_id:
            continue
        for inp in batch.get("input_batches", []):
            source = batches.get(inp["batch_id"])
            if source is None:
                msg = batch["batch_id"] + " uses missing input batch "
                msg += inp["batch_id"]
                out.add("LINEAGE_BROKEN", msg, None, batch["batch_id"])
            elif source.get("order_id") != batch.get("order_id"):
                msg = "Input batch " + inp["batch_id"]
                msg += " belongs to a different order"
                out.add("LINEAGE_BROKEN", msg, None, batch["batch_id"])


def run_compliance(documents, order_id="ORDER-001", traceability=None,
                   requirements_path=None, batches_path=None):
    reqs = load_json(requirements_path or DATA_DIR / "requirements.json")
    batch_data = load_json(batches_path or DATA_DIR / "batches.json")
    batches = {b["batch_id"]: b for b in batch_data["batches"]}

    tolerance = to_number(reqs.get("quantity_tolerance_percent"))
    threshold = to_number(reqs.get("confidence_threshold"))
    tolerance = 0 if tolerance is None else tolerance
    threshold = 0.75 if threshold is None else threshold

    type_codes = build_type_codes(reqs.get("document_types", {}))
    req_ids = {r["finding_code"]: r["requirement_id"]
               for r in reqs["requirements"]}
    docs = [normalize_document(d, type_codes) for d in documents]

    out = FindingList(req_ids)
    check_required(docs, reqs["required_documents"], type_codes, out)
    for d in docs:
        check_document(d, batches, tolerance, threshold, out)
    check_lineage(order_id, batches, traceability, out)

    findings = out.items
    exceptions = [f for f in findings if f["severity"] != "review"]
    review = [f for f in findings if f["severity"] == "review"]

    all_ids = [r["requirement_id"] for r in reqs["requirements"]]
    failed_ids = sorted({f["requirement_id"] for f in findings})
    passed_ids = [i for i in all_ids if i not in failed_ids]

    if exceptions:
        status = "NON_COMPLIANT"
    elif review:
        status = "HUMAN_REVIEW_REQUIRED"
    else:
        status = "COMPLIANT"

    return {
        "order_id": order_id,
        "compliance_status": status,
        "total_requirements": len(all_ids),
        "passed_requirements": len(passed_ids),
        "failed_requirements": len(failed_ids),
        "passed_requirement_ids": passed_ids,
        "failed_requirement_ids": failed_ids,
        "human_review_required": bool(review),
        "findings": findings,
        "exceptions": exceptions,
        "note": "Simulated validation for the hackathon MVP, not legal certification.",
    }


def evaluate_order(pdf_paths, order_id="ORDER-001"):
    """One call for the API: PDFs -> Member 1 extraction + Member 2
    traceability -> compliance result."""
    from agents.document_agent import process_document
    from agents.traceability_agent import trace_order

    documents = [process_document(str(p)) for p in pdf_paths]
    batch_data = load_json(DATA_DIR / "batches.json")
    supplier_data = load_json(DATA_DIR / "suppliers.json")
    
    traceability = trace_order(order_id, batch_data, supplier_data)
    return run_compliance(documents, order_id, traceability)


if __name__ == "__main__":
    # python agents/compliance_agent.py           -> built-in sample documents
    # python agents/compliance_agent.py --pdfs    -> real PDFs, Member 1 + 2 code
    if "--pdfs" in sys.argv:
        pdfs = sorted((ROOT / "sample_documents").glob("*.pdf"))
        print(json.dumps(evaluate_order(pdfs), indent=2))
    else:
        print(json.dumps(run_compliance(SAMPLE_DOCUMENTS), indent=2))