import json
from pathlib import Path
from fastapi import APIRouter, HTTPException
from agents.compliance_agent import evaluate_order

router = APIRouter(prefix="/orders", tags=["Compliance"])

ROOT_DIR = Path(__file__).resolve().parents[2]
SAMPLE_DIR = ROOT_DIR / "sample_documents"


@router.get("/{order_id}/compliance")
def get_compliance(order_id: str):
    if order_id != "ORDER-001":
        raise HTTPException(status_code=404, detail=f"Order {order_id} not found.")

    pdf_paths = [
        str(SAMPLE_DIR / "certificate_01.pdf"),
        str(SAMPLE_DIR / "production_record_01.pdf"),
        str(SAMPLE_DIR / "test_report_01.pdf"),
    ]

    try:
        result = evaluate_order(pdf_paths, order_id)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    return result