import json
from pathlib import Path
from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/orders", tags=["Orders"])

DATA_FILE = Path(__file__).resolve().parents[2] / "data" / "orders.json"


def load_orders():
    if not DATA_FILE.exists():
        raise HTTPException(status_code=500, detail="Orders data file not found.")
    try:
        with DATA_FILE.open("r", encoding="utf-8") as file:
            data = json.load(file)
    except json.JSONDecodeError as exc:
        raise HTTPException(status_code=500, detail="Orders JSON file is invalid.") from exc
    if isinstance(data, dict):
        data = data.get("orders", [])
    return data


@router.get("")
def list_orders():
    return load_orders()


@router.get("/{order_id}")
def get_order(order_id: str):
    orders = load_orders()
    for order in orders:
        if order.get("order_id") == order_id:
            return order
    raise HTTPException(status_code=404, detail=f"Order {order_id} not found.")