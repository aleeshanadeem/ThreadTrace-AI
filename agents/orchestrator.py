import json
from pathlib import Path
from agents.document_agent import process_document
from agents.traceability_agent import trace_order
from agents.compliance_agent import evaluate_order

ROOT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT_DIR / "data"
SAMPLE_DIR = ROOT_DIR / "sample_documents"


def load_json(filename):
    with (DATA_DIR / filename).open("r", encoding="utf-8") as f:
        return json.load(f)


def run_audit(order_id: str, pdf_paths: list = None):
    if not pdf_paths:
        pdf_paths = [
            str(SAMPLE_DIR / "certificate_01.pdf"),
            str(SAMPLE_DIR / "production_record_01.pdf"),
            str(SAMPLE_DIR / "test_report_01.pdf"),
        ]

    batches = load_json("batches.json")
    suppliers = load_json("suppliers.json")

    # Step 1: Traceability
    trace_result = trace_order(order_id, batches, suppliers)

    # Step 2: Document extraction
    extracted_docs = [process_document(p) for p in pdf_paths]

    # Step 3: Compliance
    compliance_result = evaluate_order(pdf_paths, order_id)

    return {
        "order_id": order_id,
        "audit_status": compliance_result.get("compliance_status"),
        "traceability_status": trace_result.get("traceability_status"),
        "compliance_status": compliance_result.get("compliance_status"),
        "total_findings": len(compliance_result.get("findings", [])),
        "human_review_required": compliance_result.get("human_review_required", False),
        "summary": f"Audit completed for {order_id}."
    }