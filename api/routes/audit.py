from fastapi import APIRouter
from agents.orchestrator import run_audit

router = APIRouter(prefix="/orders", tags=["Audit"])


@router.post("/{order_id}/run-audit")
def run_order_audit(order_id: str):
    return run_audit(order_id)