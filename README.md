[README.md](https://github.com/user-attachments/files/36591031/README.md)
# ThreadTrace AI - Mock Data & Validation Tests (Member 5)

> **Simulated hackathon MVP.** All suppliers, buyers, batches, documents, requirements and thresholds in this folder are **fictional mock data**. Nothing here is an official legal, regulatory or certification standard, and no output should be read as a compliance claim.

## 1. Project overview
**ThreadTrace AI: Agentic Textile Supply Chain Traceability & Export Compliance** (university hackathon).
This folder contains the shared **mock data, sample PDF documents and validation test scenarios**. The AI agents, backend services and React frontend are built by other team members.

The mock scenario follows one export order, `ORDER-001` (3,000 men's woven cotton shirts for a fictional buyer in Germany):

```
Cotton -> Spinning -> Weaving -> Dyeing -> Garment -> Export
          SUP-001     SUP-001    SUP-002   SUP-003
```

## 2. Folder structure
```
ThreadTrace_Member5/
├── README.md
├── data/
│   ├── suppliers.json      # SUP-001, SUP-002, SUP-003 and their responsible batch stages
│   ├── orders.json         # ORDER-001
│   ├── batches.json        # 5 batches + lineage + quantity explanation
│   └── requirements.json   # checklist REQ-001..REQ-008, document types, provisional thresholds
├── sample_documents/
│   ├── certificate_01.pdf        # Spinning Material Certificate (SUP-001, BATCH-YRN-001)
│   ├── production_record_01.pdf  # Garment Production Record     (SUP-003, BATCH-GAR-001)
│   └── test_report_01.pdf        # Laboratory Test Report        (SUP-002, BATCH-DYE-001)
└── tests/
    └── test_validation.py
```

## 3. Setup and installation
Requires Python 3.10+.
```bash
cd ThreadTrace_Member5
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install pytest pdfplumber
```

## 4. How to run the application
**This package contains no runnable application.** It is data and tests only. The extraction service, traceability service, compliance service and React frontend live in other team members' modules; follow their READMEs to run them. To use this data with them, point their loaders at `data/*.json` and use the PDFs in `sample_documents/` as upload inputs. Backend integration tests are not written yet because no API contract exists.

## 5. How to run the tests
```bash
pytest -v                                  # all tests
pytest tests/test_validation.py -k tc09    # only the lineage tests
```
Latest execution result (35 tests, executed on the final files):
```
35 passed in 1.38s
```
| Test ID | Scenario | Expected finding |
|---|---|---|
| TC-00 | Mock-data consistency (IDs, chain, quantities, supplier responsibilities, product description, requirements vs logic) | all consistent |
| TC-10 | Each PDF matches the JSON records (IDs, names, quantities, dates, lab result) | all consistent |
| TC-01 | Valid document / valid order | no findings, `PASS` |
| TC-02 | Missing required document | `MISSING_DOCUMENT` |
| TC-03 | Expired certificate / test report | `EXPIRED_DOCUMENT` |
| TC-04 | Supplier mismatch | `SUPPLIER_MISMATCH` |
| TC-05 | Batch mismatch | `BATCH_MISMATCH` |
| TC-06 | Quantity or unit mismatch | `QUANTITY_MISMATCH` |
| TC-07 | Low extraction confidence | `LOW_CONFIDENCE_HUMAN_REVIEW` -> `HUMAN_REVIEW`, never an automatic reject |
| TC-08 | Failed laboratory test | `TEST_FAILED` |
| TC-09 | Broken batch lineage | `LINEAGE_BROKEN` |

How the tests work: they parse the real PDFs, and for faulty-document scenarios change **one field in memory**. The rules in `validate_document()`, `validate_lineage()` and `decide()` are a small **reference implementation** of `requirements.json` for the mock data. They are **not** the team's extraction or compliance service, and no API is called. These tests prove the mock data and rules are consistent; they do not test the real services.

## 6. Mock data assumptions and limitations
**Assumptions (provisional, confirm with the team leader)**
- **Weaving:** only three suppliers exist, so `SUP-001` is treated as a composite spinning + weaving mill responsible for `BATCH-YRN-001` (spinning) and `BATCH-WVN-001` (weaving). See `responsible_batch_stages` in `suppliers.json`.
- **Product:** a men's woven cotton shirt, navy blue, in the order, the garment batch and the production record.
- **Quantities:** 1,000 kg cotton -> 950 kg yarn -> 920 kg grey fabric -> 900 kg dyed fabric -> 3,000 shirts. The garment batch consumes 850 kg; the remaining **50 kg of dyed fabric is leftover / process loss** and is not shipped (`unused_output` on `BATCH-DYE-001`).
- **Validity rule:** a document is expired if its expiry date is earlier than the batch `production_end_date` (so results do not depend on today's date).
- **`confidence_threshold = 0.75` and `quantity_tolerance_percent = 0`** are provisional until confirmed with the compliance-service owner.
- **Decision rule:** no findings = `PASS`; low confidence = `HUMAN_REVIEW`; any other finding = `FAIL`. Provisional.
- Batch IDs, finding codes and field names are mock proposals and may change before integration.

**Limitations**
- Only three PDFs exist, all valid. Faulty documents are simulated inside the tests.
- Cotton and weaving batches have no sample documents.
- Extraction confidence values in TC-07 are assumed numbers, not scores from a real extraction service.
- No backend integration tests, no frontend and no screenshots yet.
- Not an official compliance, legal or regulatory standard.

## Member 1 — AI Document Intelligence / PDF Extraction

### Overview
Implemented a PDF document extraction module for the ThreadTrace AI project. It extracts text and important information from textile supply chain documents and returns structured data for further processing.

### Technology Used
- Python
- pdfplumber
- Regular Expressions (re)
- JSON-compatible Python dictionaries

### Implemented Files

1. services/pdf_extractor.py 

Responsible for:
- Reading PDF documents using pdfplumber.
- Extracting text from all PDF pages.
- Preserving the original filename.
- Storing page-wise extracted text.
- Returning total page count.
- Reporting extraction status ("SUCCESS" or "NO_TEXT_FOUND").

2. agents/document_agent.py 

Responsible for:
- Classifying documents into:
  - CERTIFICATE
  - PRODUCTION_RECORD
  - TEST_REPORT
- Extracting important document information:
  - Document Number
  - Supplier ID
  - Supplier Name
  - Order ID
  - Batch ID
  - Issue Date
  - Expiry Date
  - Production Start Date
  - Production End Date
  - Material
  - Product
  - Input Batch ID
  - Input Quantity
  - Output Quantity
  - Overall Result
- Separating quantity into numeric value and unit.
- Providing confidence estimates for extracted fields.
- Preserving source page references.
- Returning "None" for missing information instead of fabricating values.

### Structured Output

The document agent returns a structured Python dictionary containing:

- File name
- Document type
- Document type confidence
- Total pages
- Extraction status
- Extracted fields
- Field values
- Confidence estimates
- Source page references

The returned dictionary can be serialized into JSON for integration with other project modules.

### Testing

Created:

"tests/test_document_extraction.py"

Tested the extraction module against three sample PDF documents:

1. certificate_01.pdf
2. production_record_01.pdf
3. test_report_01.pdf

### Installation

Install the required PDF extraction library:


python -m pip install pdfplumber


### Run Tests

From the project root directory, execute:


python tests/test_document_extraction.py

### Test Results

All three sample documents were successfully processed.

- Certificate classification: Passed
- Production record classification: Passed
- Test report classification: Passed
- Supplier and batch extraction: Passed
- Quantity and unit extraction: Passed
- Confidence estimates: Passed
- Source page references: Passed
- Extraction status: Passed

Final Result: All three sample document tests passed successfully.

### Notes and Limitations

- Confidence values are heuristic estimates, not scientifically calibrated probabilities.
- Missing information is returned as "None".
- OCR for image-based scanned PDFs is not currently implemented.
- Sample documents contain simulated project data and are not official certificates or compliance documents.
