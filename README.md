[README.md](https://github.com/user-attachments/files/36590308/README.md)
# ThreadTrace-AI
Generative &amp; Agentic AI Hackathon project
# ThreadTrace AI - Sample Data & Validation Tests (Member 5)

**ThreadTrace AI: Agentic Textile Supply Chain Traceability & Export Compliance** (university hackathon).
This folder holds only the **simulated data, sample PDF documents, validation tests and documentation**. The AI agents, backend services and React frontend are built by other team members.
Everything here is fictional.

## 1. Project introduction
ThreadTrace AI follows one export order, `ORDER-001` (3,000 woven cotton shirts for a fictional German buyer), through the supply chain and checks that supplier documents are complete, valid and consistent:

```
Cotton -> Spinning -> Weaving -> Dyeing -> Garment -> Export
          SUP-001     SUP-001    SUP-002   SUP-003
```

## 2. Objectives
1. Give the team one consistent set of IDs, batches and quantities.
2. Provide realistic sample PDFs with searchable text.
3. Define the compliance checklist (`requirements.json`).
4. Provide test scenarios for valid, missing, expired, wrong-supplier, wrong-batch, wrong-quantity, failed-lab-test and low-confidence cases.

## 3. Technology
Python 3.10+, `pytest`, `pdfplumber`. Sample PDFs were generated with `reportlab` (generator not included).

## 4. Folder structure
```
ThreadTrace_Member5/
├── README.md
├── data/
│   ├── suppliers.json      # SUP-001, SUP-002, SUP-003
│   ├── orders.json         # ORDER-001
│   ├── batches.json        # 5 batches + lineage
│   └── requirements.json   # compliance checklist (REQ-001..REQ-008), thresholds
├── sample_documents/
│   ├── certificate_01.pdf        # Spinning Material Certificate  (SUP-001, BATCH-YRN-001)
│   ├── production_record_01.pdf  # Garment Production Record      (SUP-003, BATCH-GAR-001)
│   └── test_report_01.pdf        # Laboratory Test Report         (SUP-002, BATCH-DYE-001)
└── tests/
    └── test_validation.py
```

## 5. Sample data explanation
| Batch | Stage | Supplier | Input | Output |
|---|---|---|---|---|
| `BATCH-COT-001` | Cotton | - | - | 1,000 kg |
| `BATCH-YRN-001` | Spinning | SUP-001 | 1,000 kg | 950 kg |
| `BATCH-WVN-001` | Weaving | SUP-001 (assumed) | 950 kg | 920 kg |
| `BATCH-DYE-001` | Dyeing | SUP-002 | 920 kg | 900 kg |
| `BATCH-GAR-001` | Garment | SUP-003 | 850 kg | 3,000 pcs |

| PDF | Document number | Supplier / Batch | Key values |
|---|---|---|---|
| `certificate_01.pdf` | CERT-SPN-2026-0001 | SUP-001 / BATCH-YRN-001 | issued 2026-08-26, expires 2027-08-25, 950 kg |
| `production_record_01.pdf` | PR-GAR-2026-0001 | SUP-003 / BATCH-GAR-001 | 2026-09-30 to 2026-10-28, 3,000 pcs |
| `test_report_01.pdf` | TR-DYE-2026-0001 | SUP-002 / BATCH-DYE-001 | issued 2026-09-25, expires 2027-09-24, 900 kg, Overall Result PASS |

Cotton and weaving have no sample document. All three PDFs are valid; faulty documents are simulated inside the tests (section 7).

## 6. Installation and running tests
```bash
cd ThreadTrace_Member5
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install pytest pdfplumber
pytest -v
```

## 7. Test scenarios
| Test ID | Scenario | Input | Expected |
|---|---|---|---|
| TC-00 | Data consistency | data/*.json, PDFs | Same IDs everywhere, lineage complete, quantities consistent |
| TC-01 | Valid documents | the 3 real PDFs | No findings |
| TC-02 | Missing document | submission without the production record | `MISSING_DOCUMENT` for SUP-003 / BATCH-GAR-001 |
| TC-03 | Expired | certificate expiry changed to 2026-02-28 | `EXPIRED_DOCUMENT` |
| TC-04 | Wrong supplier | production record supplier changed to SUP-002 | `SUPPLIER_MISMATCH` |
| TC-05 | Wrong batch | certificate batch changed to BATCH-YRN-009 | `BATCH_MISMATCH` |
| TC-06 | Wrong quantity | 2,400 pcs (or wrong unit) | `QUANTITY_MISMATCH` |
| TC-07 | Low confidence | assumed confidence 0.60 / 0.10 (threshold 0.75) | `LOW_CONFIDENCE_HUMAN_REVIEW` |
| TC-08 | Failed lab test | test report result changed to FAIL | `TEST_FAILED` |

**Important:** the faulty documents are created by changing one parsed field of a real PDF in memory. The rules in `validate_document()` are a small reference implementation of `requirements.json`, **not** the team's extraction or compliance service, and no API is called. Confidence scores in TC-07 are assumed values.

## 8. Expected output (as executed when this package was built)
```
18 passed in 0.84s
```
This only proves the sample data, PDFs and rules are consistent. It does not test the real services.

## 9. Demo scenarios
1. Upload all three PDFs: everything green, lineage complete.
2. Upload only certificate and test report: production record reported missing.
3. Show an expired certificate, supplier mismatch, batch mismatch and quantity mismatch (change one value in a copy of a PDF or use the team's test mode).
4. Show a failed lab test and a low-confidence extraction going to human review.

## 10. Known limitations
- IDs, schemas, finding codes and the 0.75 confidence threshold are provisional until confirmed.
- Weaving is assumed to be done by SUP-001 because only three suppliers were specified.
- Only 3 PDFs exist; faulty documents are simulated in tests, not stored as files.
- No integration with the extraction, traceability or compliance services yet (no API contract). Replace the reference functions in `tests/test_validation.py` once the contract is known.
- No frontend screenshots yet.
