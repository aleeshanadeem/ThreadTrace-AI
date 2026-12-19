
import json
import copy
import unittest
from pathlib import Path

from services.batch_validator import validate_batches
from agents.traceability_agent import trace_order


ROOT = Path(__file__).resolve().parents[1]

with open(ROOT / "data" / "batches.json", encoding="utf-8") as f:
    BATCH_DATA = json.load(f)

with open(ROOT / "data" / "Suppliers.json", encoding="utf-8") as f:
    SUPPLIER_DATA = json.load(f)


class TraceabilityTests(unittest.TestCase):

    def test_valid_complete_lineage(self):
        result = trace_order(
            "ORDER-001",
            copy.deepcopy(BATCH_DATA),
            copy.deepcopy(SUPPLIER_DATA)
        )
        self.assertEqual(result["traceability_status"], "VALID")
        self.assertEqual(result["total_stages_found"], 5)

    def test_missing_input_batch(self):
        data = copy.deepcopy(BATCH_DATA)
        data["batches"][1]["input_batches"][0]["batch_id"] = "MISSING-001"

        result = validate_batches(data, SUPPLIER_DATA, "ORDER-001")
        self.assertTrue(result["issues"])

    def test_invalid_batch_relationship(self):
        data = copy.deepcopy(BATCH_DATA)
        data["batches"][1]["input_batches"][0]["batch_id"] = "BATCH-DYE-001"

        result = validate_batches(data, SUPPLIER_DATA, "ORDER-001")
        self.assertTrue(result["issues"])

    def test_unknown_supplier(self):
        data = copy.deepcopy(BATCH_DATA)
        data["batches"][1]["supplier_id"] = "SUP-999"

        result = validate_batches(data, SUPPLIER_DATA, "ORDER-001")
        self.assertTrue(result["issues"])

    def test_supplier_mismatch(self):
        data = copy.deepcopy(BATCH_DATA)
        data["batches"][1]["supplier_id"] = "SUP-002"

        result = validate_batches(data, SUPPLIER_DATA, "ORDER-001")
        self.assertTrue(result["issues"])

    def test_duplicate_batch_id(self):
        data = copy.deepcopy(BATCH_DATA)
        data["batches"].append(copy.deepcopy(data["batches"][0]))

        result = validate_batches(data, SUPPLIER_DATA, "ORDER-001")
        codes = [i["code"] for i in result["issues"]]
        self.assertIn("DUPLICATE_BATCH_ID", codes)

    def test_broken_lineage(self):
        data = copy.deepcopy(BATCH_DATA)
        data["batches"][4]["input_batches"] = []

        result = validate_batches(data, SUPPLIER_DATA, "ORDER-001")
        self.assertTrue(result["issues"])

    def test_incorrect_order_association(self):
        data = copy.deepcopy(BATCH_DATA)
        data["batches"][2]["order_id"] = "ORDER-999"

        result = validate_batches(data, SUPPLIER_DATA, "ORDER-001")
        self.assertTrue(result["issues"])

    def test_missing_final_garment_batch(self):
        data = copy.deepcopy(BATCH_DATA)
        data["batches"] = [
            b for b in data["batches"]
            if b["stage"] != "GARMENT"
        ]

        result = validate_batches(data, SUPPLIER_DATA, "ORDER-001")
        self.assertTrue(result["issues"])


if __name__ == "__main__":
    unittest.main()
