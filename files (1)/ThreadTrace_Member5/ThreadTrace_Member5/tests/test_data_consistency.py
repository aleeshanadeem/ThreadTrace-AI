"""
TC-00 | Data consistency across data/*.json and sample_documents/manifest.json.
Runs today (no backend). Guards the rule: every ID must match in every file.
"""
from helpers import batch_by_id, load_batches, load_manifest, load_orders, load_suppliers, DOCS_DIR, ROOT


def test_tc00_json_files_load_and_are_valid():
    # json.load raises if a file is malformed
    assert load_orders()["orders"]
    assert load_suppliers()["suppliers"]
    assert load_batches()["batches"]


def test_tc00_supplier_ids_are_consistent():
    order = load_orders()["orders"][0]
    supplier_ids = {s["supplier_id"] for s in load_suppliers()["suppliers"]}
    assert supplier_ids == {"SUP-001", "SUP-002", "SUP-003"}
    assert set(order["supplier_ids"]) == supplier_ids
    for b in load_batches()["batches"]:
        assert b["supplier_id"] is None or b["supplier_id"] in supplier_ids


def test_tc00_order_and_batch_ids_are_consistent():
    order = load_orders()["orders"][0]
    batch_ids = {b["batch_id"] for b in load_batches()["batches"]}
    assert order["order_id"] == "ORDER-001"
    assert set(order["batch_chain"]) == batch_ids
    assert order["final_batch_id"] in batch_ids
    assert all(b["order_id"] == order["order_id"] for b in load_batches()["batches"])


def test_tc00_lineage_links_are_valid():
    for b in load_batches()["batches"]:
        for inp in b["input_batches"]:
            assert batch_by_id(inp["batch_id"]) is not None, f"{b['batch_id']} consumes unknown batch"


def test_tc00_quantities_are_physically_consistent():
    """Each stage may not output more mass than it takes in; final output equals the order quantity."""
    for b in load_batches()["batches"]:
        if b["stage"] in ("SPINNING", "DYEING"):
            total_in = sum(i["quantity"] for i in b["input_batches"])
            assert b["output"]["quantity"] <= total_in
    order = load_orders()["orders"][0]
    final = batch_by_id(order["final_batch_id"])
    assert final["output"]["quantity"] == order["quantity"]["value"]
    assert final["output"]["unit"] == order["quantity"]["unit"]


def test_tc00_required_certificates_match_batches():
    order = load_orders()["orders"][0]
    for req in order["required_certificates"]:
        batch = batch_by_id(req["batch_id"])
        assert batch is not None and batch["supplier_id"] == req["supplier_id"]


def test_tc00_manifest_files_exist_and_batch_files_exist():
    for d in load_manifest()["documents"]:
        assert (DOCS_DIR / d["file"]).is_file(), d["file"]
    for b in load_batches()["batches"]:
        if b["certificate_file"]:
            assert (ROOT / b["certificate_file"]).is_file(), b["certificate_file"]
