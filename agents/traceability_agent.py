
from services.batch_validator import validate_batches


def trace_order(order_id, batches_data, suppliers_data):
    """
    Build and validate the supply-chain lineage for an export order.
    """

    validation_result = validate_batches(
        batches_data,
        suppliers_data,
        order_id
    )

    batches = batches_data.get("batches", [])

    order_batches = [
        batch for batch in batches
        if batch.get("order_id") == order_id
    ]

    stage_order = [
        "COTTON",
        "SPINNING",
        "WEAVING",
        "DYEING",
        "GARMENT"
    ]

    lineage = []

    for stage in stage_order:
        for batch in order_batches:
            batch_stage = batch.get("stage", "").upper()

            if batch_stage == stage or (
                stage == "GARMENT"
                and batch_stage == "GARMENT_MANUFACTURING"
            ):
                lineage.append({
                    "stage": stage,
                    "batch_id": batch.get("batch_id"),
                    "supplier_id": batch.get("supplier_id"),
                    "output": batch.get("output")
                })

    report = {
        "order_id": order_id,
        "traceability_status": validation_result[
            "validation_status"
        ],
        "lineage": lineage,
        "total_stages_found": len(lineage),
        "validation": validation_result
    }

    return report
