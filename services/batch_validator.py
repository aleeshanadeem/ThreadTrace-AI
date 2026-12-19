
EXPECTED_STAGES = [
    "COTTON",
    "SPINNING",
    "WEAVING",
    "DYEING",
    "GARMENT",
]

STAGE_ALIASES = {
    "GARMENT_MANUFACTURING": "GARMENT",
}


def normalize_stage(stage):
    stage = str(stage or "").upper()
    return STAGE_ALIASES.get(stage, stage)


def validate_batches(batches_data, suppliers_data, order_id=None):
    """
    Validate batch IDs, suppliers, parent relationships,
    order association and textile supply-chain lineage.
    """

    batches = batches_data.get("batches", [])
    suppliers = suppliers_data.get("suppliers", [])

    issues = []
    warnings = []

    def add_issue(code, message, batch_id=None):
        issue = {
            "code": code,
            "message": message
        }
        if batch_id:
            issue["batch_id"] = batch_id
        issues.append(issue)

    batch_map = {}

    for batch in batches:
        batch_id = batch.get("batch_id")

        if not batch_id:
            add_issue("MISSING_BATCH_ID", "A batch has no batch_id.")
            continue

        if batch_id in batch_map:
            add_issue(
                "DUPLICATE_BATCH_ID",
                f"Duplicate batch ID: {batch_id}",
                batch_id
            )
        else:
            batch_map[batch_id] = batch

    supplier_map = {}

    for supplier in suppliers:
        supplier_id = supplier.get("supplier_id")
        if supplier_id:
            supplier_map[supplier_id] = supplier
    if order_id is None:
        order_ids = list({
            b.get("order_id")
            for b in batches
            if b.get("order_id")
        })
        if len(order_ids) == 1:
            order_id = order_ids[0]

    order_batches = [
        b for b in batches
        if b.get("order_id") == order_id
    ]

    if not order_batches:
        add_issue(
            "ORDER_NOT_FOUND",
            f"No batches found for order {order_id}."
        )

    for batch in order_batches:
        batch_id = batch.get("batch_id")
        stage = normalize_stage(batch.get("stage"))
        supplier_id = batch.get("supplier_id")
        inputs = batch.get("input_batches", [])

        if stage not in EXPECTED_STAGES:
            add_issue(
                "INVALID_STAGE",
                f"Unknown stage: {stage}",
                batch_id
            )

        if stage == "COTTON":
            if inputs:
                add_issue(
                    "INVALID_COTTON_INPUT",
                    "Cotton should not have a parent batch.",
                    batch_id
                )
            if supplier_id is not None:
                warnings.append(
                    f"{batch_id}: Cotton supplier is specified; "
                    "verify its assignment."
                )

        if stage != "COTTON":
            if not supplier_id:
                add_issue(
                    "MISSING_SUPPLIER",
                    "Supplier ID is missing.",
                    batch_id
                )
            elif supplier_id not in supplier_map:
                add_issue(
                    "UNKNOWN_SUPPLIER",
                    f"Supplier {supplier_id} does not exist.",
                    batch_id
                )
            else:
                supplier = supplier_map[supplier_id]

                allowed_stages = [
                    normalize_stage(s)
                    for s in supplier.get(
                        "responsible_batch_stages",
                        supplier.get("capabilities", [])
                    )
                ]

                if stage not in allowed_stages:
                    add_issue(
                        "SUPPLIER_STAGE_MISMATCH",
                        f"Supplier {supplier_id} is not assigned "
                        f"to stage {stage}.",
                        batch_id
                    )

                responsible_batches = supplier.get(
                    "responsible_batches"
                )

                if (
                    responsible_batches is not None
                    and batch_id not in responsible_batches
                ):
                    add_issue(
                        "SUPPLIER_BATCH_MISMATCH",
                        f"Supplier {supplier_id} is not assigned "
                        f"to batch {batch_id}.",
                        batch_id
                    )

        expected_index = EXPECTED_STAGES.index(stage) if (
            stage in EXPECTED_STAGES
        ) else -1

        if stage != "COTTON" and not inputs:
            add_issue(
                "MISSING_INPUT_BATCH",
                "Non-cotton batch has no input batch.",
                batch_id
            )

        for parent in inputs:
            parent_id = parent.get("batch_id")

            if parent_id not in batch_map:
                add_issue(
                    "MISSING_PARENT_BATCH",
                    f"Input batch {parent_id} does not exist.",
                    batch_id
                )
                continue

            parent_batch = batch_map[parent_id]

            if parent_batch.get("order_id") != order_id:
                add_issue(
                    "PARENT_ORDER_MISMATCH",
                    f"Parent batch {parent_id} belongs to "
                    "another order.",
                    batch_id
                )

            parent_stage = normalize_stage(
                parent_batch.get("stage")
            )

            if (
                expected_index <= 0
                or parent_stage != EXPECTED_STAGES[expected_index - 1]
            ):
                add_issue(
                    "INVALID_BATCH_RELATIONSHIP",
                    f"{parent_stage} cannot directly feed "
                    f"{stage}.",
                    batch_id
                )

            parent_output = parent_batch.get("output", {})
            consumed = parent.get("quantity")
            produced = parent_output.get("quantity")

            if (
                consumed is not None
                and produced is not None
            ):
                if parent_output.get("unit") != parent.get("unit"):
                    add_issue(
                        "UNIT_MISMATCH",
                        f"Quantity units do not match for {parent_id}.",
                        batch_id
                    )
                elif consumed > produced:
                    add_issue(
                        "QUANTITY_EXCEEDED",
                        f"Consumed quantity exceeds output "
                        f"of {parent_id}.",
                        batch_id
                    )

    stage_batches = {
        normalize_stage(b.get("stage")): b
        for b in order_batches
        if normalize_stage(b.get("stage")) in EXPECTED_STAGES
    }

    for stage in EXPECTED_STAGES:
        if stage not in stage_batches:
            add_issue(
                "MISSING_STAGE",
                f"Missing required stage: {stage}."
            )

    if "GARMENT" in stage_batches:
        garment = stage_batches["GARMENT"]

        if not garment.get("batch_id"):
            add_issue(
                "MISSING_FINAL_BATCH_ID",
                "Final garment batch has no ID."
            )

        if not garment.get("order_id") == order_id:
            add_issue(
                "FINAL_ORDER_MISMATCH",
                "Garment batch is not linked to the requested order.",
                garment.get("batch_id")
            )

    visited = set()
    active = set()

    def visit(batch_id):
        if batch_id in active:
            add_issue(
                "LINEAGE_CYCLE",
                f"Cycle detected at batch {batch_id}.",
                batch_id
            )
            return

        if batch_id in visited or batch_id not in batch_map:
            return

        active.add(batch_id)

        for parent in batch_map[batch_id].get(
            "input_batches", []
        ):
            parent_id = parent.get("batch_id")
            if parent_id in batch_map:
                visit(parent_id)

        active.remove(batch_id)
        visited.add(batch_id)

    if "GARMENT" in stage_batches:
        visit(stage_batches["GARMENT"]["batch_id"])

        for batch in order_batches:
            if batch.get("batch_id") not in visited:
                warnings.append(
                    f"Batch {batch.get('batch_id')} is not "
                    "connected to the final garment lineage."
                )

    return {
        "order_id": order_id,
        "validation_status": (
            "VALID" if not issues else "INVALID"
        ),
        "total_batches": len(order_batches),
        "issues": issues,
        "warnings": warnings
    }
