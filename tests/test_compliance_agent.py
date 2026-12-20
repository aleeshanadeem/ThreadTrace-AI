import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from agents.compliance_agent import SAMPLE_DOCUMENTS, run_compliance  # noqa: E402
from services.evidence_matcher import match_documents  # noqa: E402

# Member 2's output format (valid lineage for ORDER-001).
TRACE_OK = {
    "order_id": "ORDER-001",
    "traceability_status": "VALID",
    "lineage": [],
    "total_stages_found": 5,
    "validation": {
        "order_id": "ORDER-001",
        "validation_status": "VALID",
        "total_batches": 5,
        "issues": [],
        "warnings": [],
    },
}


def codes(result):
    return [f["finding_code"] for f in result["findings"]]


class ComplianceAgentTests(unittest.TestCase):
    def docs(self):
        return copy.deepcopy(SAMPLE_DOCUMENTS)

    def test_all_required_documents_present(self):
        result = run_compliance(self.docs(), traceability=TRACE_OK)
        self.assertNotIn("MISSING_DOCUMENT", codes(result))

    def test_missing_required_document(self):
        docs = [d for d in self.docs() if d["document_type"] != "TEST_REPORT"]
        result = run_compliance(docs, traceability=TRACE_OK)
        self.assertIn("MISSING_DOCUMENT", codes(result))
        self.assertEqual(result["compliance_status"], "NON_COMPLIANT")
        self.assertIn("REQ-001", result["failed_requirement_ids"])

    def test_expired_document(self):
        docs = self.docs()
        docs[0]["fields"]["expiry_date"]["value"] = "2026-08-01"
        result = run_compliance(docs, traceability=TRACE_OK)
        self.assertIn("EXPIRED_DOCUMENT", codes(result))

    def test_supplier_mismatch(self):
        docs = self.docs()
        docs[0]["fields"]["supplier_id"]["value"] = "SUP-002"
        result = run_compliance(docs, traceability=TRACE_OK)
        self.assertIn("SUPPLIER_MISMATCH", codes(result))

    def test_batch_mismatch(self):
        docs = self.docs()
        docs[0]["fields"]["batch_id"]["value"] = "BATCH-XXX-999"
        result = run_compliance(docs, traceability=TRACE_OK)
        self.assertIn("BATCH_MISMATCH", codes(result))

    def test_quantity_mismatch(self):
        docs = self.docs()
        docs[2]["fields"]["output_quantity"]["numeric_value"] = 2800
        result = run_compliance(docs, traceability=TRACE_OK)
        self.assertIn("QUANTITY_MISMATCH", codes(result))

    def test_failed_laboratory_test(self):
        docs = self.docs()
        docs[1]["fields"]["overall_result"]["value"] = "FAIL"
        result = run_compliance(docs, traceability=TRACE_OK)
        self.assertIn("TEST_FAILED", codes(result))

    def test_low_confidence_goes_to_human_review(self):
        docs = self.docs()
        docs[2]["fields"]["output_quantity"]["confidence"] = 0.5
        docs[2]["fields"]["output_quantity"]["numeric_value"] = 2800
        result = run_compliance(docs, traceability=TRACE_OK)
        self.assertIn("LOW_CONFIDENCE_HUMAN_REVIEW", codes(result))
        self.assertNotIn("QUANTITY_MISMATCH", codes(result))
        self.assertTrue(result["human_review_required"])
        self.assertEqual(result["compliance_status"], "HUMAN_REVIEW_REQUIRED")
        self.assertEqual(result["exceptions"], [])

    def test_missing_value_is_not_invented(self):
        docs = self.docs()
        docs[1]["fields"]["overall_result"] = {
            "value": None, "confidence": 0.0, "source_pages": []}
        result = run_compliance(docs, traceability=TRACE_OK)
        self.assertNotIn("TEST_FAILED", codes(result))
        self.assertEqual(result["compliance_status"], "HUMAN_REVIEW_REQUIRED")

    def test_broken_lineage_from_traceability_output(self):
        trace = copy.deepcopy(TRACE_OK)
        trace["traceability_status"] = "INVALID"
        trace["validation"]["validation_status"] = "INVALID"
        trace["validation"]["issues"] = ["BATCH-WVN-001 has missing input batch"]
        result = run_compliance(self.docs(), traceability=trace)
        self.assertIn("LINEAGE_BROKEN", codes(result))
        self.assertEqual(result["compliance_status"], "NON_COMPLIANT")

    def test_broken_lineage_checked_from_batches_file(self):
        data = json.loads((ROOT / "data" / "batches.json").read_text(encoding="utf-8"))
        for batch in data["batches"]:
            if batch["batch_id"] == "BATCH-WVN-001":
                batch["input_batches"][0]["batch_id"] = "BATCH-MISSING"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "batches.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            result = run_compliance(self.docs(), batches_path=path)
        self.assertIn("LINEAGE_BROKEN", codes(result))

    def test_valid_compliant_scenario(self):
        result = run_compliance(self.docs(), traceability=TRACE_OK)
        self.assertEqual(result["order_id"], "ORDER-001")
        self.assertEqual(result["compliance_status"], "COMPLIANT")
        self.assertEqual(result["findings"], [])
        self.assertEqual(result["exceptions"], [])
        self.assertFalse(result["human_review_required"])
        self.assertEqual(result["total_requirements"], 8)
        self.assertEqual(result["passed_requirements"], 8)
        self.assertEqual(result["failed_requirements"], 0)

    def test_evidence_matcher_matched_and_missing(self):
        required = [
            {"supplier_id": "SUP-001", "batch_id": "BATCH-YRN-001",
             "document_type": "CERTIFICATE"},
            {"supplier_id": "SUP-002", "batch_id": "BATCH-DYE-001",
             "document_type": "TEST_REPORT"},
        ]
        docs = self.docs()[:1]
        result = match_documents(docs, required)
        self.assertEqual(len(result["matched"]), 1)
        self.assertEqual(result["matched"][0]["document"], "certificate_01.pdf")
        self.assertEqual(result["missing"][0]["document_type"], "TEST_REPORT")

    def test_evidence_matcher_wrong_batch_is_missing(self):
        required = [{"supplier_id": "SUP-001", "batch_id": "BATCH-YRN-001",
                     "document_type": "CERTIFICATE"}]
        docs = self.docs()[:1]
        docs[0]["fields"]["batch_id"]["value"] = "BATCH-OTHER-001"
        result = match_documents(docs, required)
        self.assertEqual(result["matched"], [])
        self.assertEqual(len(result["missing"]), 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)