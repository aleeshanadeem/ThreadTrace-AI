import json
from pathlib import Path
from fastapi import APIRouter, HTTPException
from agents.traceability_agent import trace_order

router = APIRouter(prefix="/orders", tags=["Traceability"])

DATA_DIR = Path(__file__).resolve().parents[2] / "data"


def load_json(filename):
    with (DATA_DIR / filename).open("r", encoding="utf-8") as f:
        return json.load(f)


@router.get("/{order_id}/traceability")
def get_traceability(order_id: str):
    batches_data = load_json("batches.json")
    suppliers_data = load_json("suppliers.json")

    try:
        result = trace_order(order_id, batches_data, suppliers_data)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    return result