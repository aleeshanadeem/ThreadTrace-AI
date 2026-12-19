# ThreadTrace AI - Sample Data, QA & Demo Package (Member 5)

> **ThreadTrace AI: Agentic Textile Supply Chain Traceability & Export Compliance**
> University hackathon project. This folder contains the **sample data, sample documents, tests and documentation** only. The AI agents, backend services and React frontend are built by other team members.

All data is **simulated and fictional**. No real suppliers, buyers or certificates are used.

## 1. Introduction

ThreadTrace AI traces a single export order (`ORDER-001`) through a textile supply chain and checks supplier certificates for compliance:

```
Cotton -> Spinning -> Cotton Yarn -> Dyeing -> Dyed Fabric -> Garment Manufacturing -> Finished Garments -> Export
          SUP-001                    SUP-002                   SUP-003
```

## 2. Objectives of this package
1. Provide consistent sample data (orders, suppliers, batches, lineage).
2. Provide realistic fictional certificate PDFs, including deliberately faulty ones.
3. Provide tests for the seven compliance scenarios (valid, missing, expired, wrong supplier, wrong batch, wrong quantity, low confidence).
4. Provide documentation and demo scenarios.

## 3. Technology overview
Python 3.10+ | `pytest` (tests) | `pdfplumber` (read PDF text in tests) | `reportlab` + `Pillow` (generate PDFs) | `requests` (integration tests only). No backend is required to run today's tests.

## 4. Folder structure
```
ThreadTrace_Member5/
├── README.md
├── requirements.txt
├── pytest.ini
├── data/
│   ├── orders.json              # ORDER-001 and required certificates
│   ├── suppliers.json           # SUP-001, SUP-002, SUP-003
│   └── batches.json             # 4 batches, lineage, quantities
├── sample_documents/
│   ├── manifest.json            # what is printed on each PDF + intended finding
│   ├── *_certificate_valid.pdf  # 3 valid certificates
│   └── problem_*.pdf            # 5 faulty certificates
├── tests/
│   ├── api_contract.json        # PLACEHOLDER (all null) for the real API contract
│   ├── helpers.py, conftest.py
│   ├── test_data_consistency.py
│   ├── test_valid_document.py
│   ├── test_missing_evidence.py
│   ├── test_expired_certificate.py
│   ├── test_supplier_mismatch.py
│   ├── test_batch_mismatch.py
│   ├── test_quantity_mismatch.py
│   └── test_low_confidence_review.py
├── scripts/
│   ├── generate_sample_pdfs.py  # rebuilds PDFs + manifest
│   └── generate_test_report.py  # runs tests, writes documentation/test_report.md
├── documentation/               # assumptions, demo scenarios, checklist, test report, GitHub steps
└── screenshots/
```

## 5. Sample data explanation
| Batch | Stage | Supplier | Input | Output |
|---|---|---|---|---|
| `BATCH-COT-001` | Raw cotton | - | - | 1,000 kg |
| `BATCH-YRN-001` | Spinning | SUP-001 | 1,000 kg cotton | 950 kg yarn |
| `BATCH-FAB-001` | Dyeing | SUP-002 | 950 kg yarn | 900 kg fabric |
| `BATCH-GAR-001` | Garments | SUP-003 | 850 kg fabric | 3,000 pcs (= ORDER-001 quantity) |

| PDF | Certificate | Defect | Intended finding |
|---|---|---|---|
| `spinning_certificate_valid.pdf` | CERT-SPN-2026-0001 | none | VALID |
| `dyeing_certificate_valid.pdf` | CERT-DYE-2026-0001 | none | VALID |
| `garment_certificate_valid.pdf` | CERT-GAR-2026-0001 | none | VALID |
| `problem_dyeing_certificate_expired.pdf` | CERT-DYE-2025-0099 | expired 2026-02-28 | EXPIRED_CERTIFICATE |
| `problem_garment_certificate_supplier_mismatch.pdf` | CERT-GAR-2026-0002 | prints SUP-002, should be SUP-003 | SUPPLIER_MISMATCH |
| `problem_spinning_certificate_batch_mismatch.pdf` | CERT-SPN-2026-0002 | prints BATCH-YRN-009 | BATCH_MISMATCH |
| `problem_garment_certificate_quantity_mismatch.pdf` | CERT-GAR-2026-0003 | 2,400 pcs instead of 3,000 | QUANTITY_MISMATCH |
| `problem_spinning_certificate_low_quality_scan.pdf` | (copy of CERT-SPN-2026-0001) | blurred image-only scan | LOW_CONFIDENCE_HUMAN_REVIEW |
| *(missing)* | - | submission without the garment certificate | MISSING_CERTIFICATE |

All PDFs except the low-quality scan contain searchable text. The scan is image-only on purpose.
IDs, batch IDs and finding codes are **provisional**: see `documentation/assumptions.md`.

## 6. Installation
```bash
cd ThreadTrace_Member5
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## 7. Running the tests
```bash
pytest -v -rs                       # everything (integration tests are skipped until configured)
pytest tests/test_expired_certificate.py -v
pytest -m "not integration"         # fixture checks only
pytest -m integration -rs           # integration checks only
python scripts/generate_test_report.py   # re-run and refresh documentation/test_report.md
```
**Two kinds of tests**
- **Fixture tests (run now).** Confirm each sample file contains exactly the intended defect, using small reference rules in `tests/helpers.py`. These rules are a QA oracle for our fixtures, **not** the team's extraction or compliance logic.
- **Integration tests (marked `integration`).** Call the real services via `tests/api_contract.json`. Every value there is `null`, so they **skip** until the team provides the real contract. No endpoint has been invented.

## 8. Expected outputs
As executed when this package was built (see `documentation/test_report.md`):
```
25 passed, 9 skipped
```
The 9 skipped tests are integration tests that have **not been run**. Once the contract is filled in, they should pass if the services behave as described in the table in section 5. A failing integration test then points to a real defect to report to the owner of that service.

## 9. Demo scenarios
Seven scenarios (D1 clean order, D2 missing certificate, D3 expired, D4 wrong supplier, D5 wrong batch, D6 quantity mismatch, D7 low-quality scan) are in `documentation/demo_scenarios.md`.

## 10. Known limitations
- Batch IDs, schemas and finding codes are provisional until confirmed by the team leader.
- Integration tests are skipped: the extraction/compliance/traceability services are untested by this package.
- Only one order, three suppliers and one batch per stage; no multi-order or split-batch cases.
- The missing-evidence integration test needs an order-level API operation that is not yet defined.
- The low-confidence scan is synthetic (degraded programmatically), not a real scanner output.
- UI screenshots are pending until the React frontend is runnable.

## 11. Contributing / updating data
Edit `data/*.json` and `scripts/generate_sample_pdfs.py` together, regenerate PDFs, then re-run the tests. See `documentation/assumptions.md`.
