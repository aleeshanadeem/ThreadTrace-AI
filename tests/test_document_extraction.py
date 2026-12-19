import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from agents.document_agent import process_document


SAMPLE_FILES = [
    ("certificate_01.pdf", "CERTIFICATE"),
    ("production_record_01.pdf", "PRODUCTION_RECORD"),
    ("test_report_01.pdf", "TEST_REPORT"),
]


def test_sample_documents():
    sample_folder = PROJECT_ROOT / "sample_documents"

    for filename, expected_type in SAMPLE_FILES:
        pdf_path = sample_folder / filename
        result = process_document(pdf_path)

        assert result["document_type"] == expected_type
        assert result["total_pages"] >= 1
        assert result["fields"]["supplier_id"]["value"] is not None
        assert result["fields"]["batch_id"]["value"] is not None

        print(f"\n{'=' * 40}")
        print("FILE:", filename)
        print("Document type:", result["document_type"])
        print("Supplier:", result["fields"]["supplier_id"]["value"])
        print("Batch:", result["fields"]["batch_id"]["value"])

        print(
            "Document number:",
            result["fields"]["document_number"]["value"]
        )

        print(
            "Output quantity:",
            result["fields"]["output_quantity"]["value"]
        )

        print(
            "Numeric quantity:",
            result["fields"]["output_quantity"]["numeric_value"]
        )

        print(
            "Unit:",
            result["fields"]["output_quantity"]["unit"]
        )

        print(
            "Confidence:",
            result["fields"]["output_quantity"]["confidence"]
        )

        print(
            "Source pages:",
            result["fields"]["output_quantity"]["source_pages"]
        )

        print(
            "Issue date:",
            result["fields"]["issue_date"]["value"]
        )

        print("Total pages:", result["total_pages"])
        print("Extraction status:", result["extraction_status"])

        assert result["fields"]["output_quantity"]["numeric_value"] is not None
        assert result["fields"]["output_quantity"]["unit"] is not None
        assert result["fields"]["output_quantity"]["source_pages"]
        assert result["fields"]["output_quantity"]["confidence"] > 0


if __name__ == "__main__":
    test_sample_documents()
    print("\nALL THREE SAMPLE DOCUMENTS PASSED!")
