# Provisional Assumptions (no contract was provided)

No schemas, batch IDs or API contracts had been supplied when this package was built. Everything below is a
**proposal by Member 5**. Nothing here is a confirmed team decision. Please confirm or correct it with the team leader.

## IDs
| Item | Value | Status |
|---|---|---|
| Order | `ORDER-001` | Given |
| Suppliers | `SUP-001` spinning, `SUP-002` dyeing, `SUP-003` garments | Given |
| Raw cotton batch | `BATCH-COT-001` | **Proposed** |
| Yarn batch | `BATCH-YRN-001` (SUP-001) | **Proposed** |
| Fabric batch | `BATCH-FAB-001` (SUP-002) | **Proposed** |
| Garment batch | `BATCH-GAR-001` (SUP-003) | **Proposed** |
| Certificate numbers | `CERT-SPN-/DYE-/GAR-2026-000N` | **Proposed** |

## Schemas
- Field names in `data/*.json` (`order_id`, `supplier_id`, `batch_id`, `input_batches`, `output`, ...) are proposed. Each file has `"schema_version": "0.1-provisional"`.
- Quantities are `{ "quantity": n, "unit": "kg" | "pcs" }`. Dates are ISO `YYYY-MM-DD`.

## Business rules used by the fixtures
- A certificate is **expired** if its expiry date is before the batch's `production_end_date` (not today's date, so tests are stable).
- A certificate **quantity mismatch** means the certificate's output quantity differs from the batch's recorded output.
- **Supplier mismatch**: certificate supplier ID differs from the batch's `supplier_id`. **Batch mismatch**: certificate batch ID is not in `batches.json`.
- Raw cotton (`BATCH-COT-001`) has no supplier and no certificate (raw-material sourcing is out of scope).

## Finding codes (provisional)
`VALID`, `MISSING_CERTIFICATE`, `EXPIRED_CERTIFICATE`, `SUPPLIER_MISMATCH`, `BATCH_MISMATCH`, `QUANTITY_MISMATCH`, `LOW_CONFIDENCE_HUMAN_REVIEW`.
If the compliance service uses other names, fill `finding_code_map` in `tests/api_contract.json`.

## Information needed from teammates to enable integration tests
1. **Extraction service:** base URL, endpoint path + HTTP method for analysing/uploading one PDF, upload field name, response JSON shape (extracted fields, confidence score).
2. **Compliance service:** how findings are returned (field name, code values) and an order-level operation for missing-evidence checks.
3. **Traceability service:** endpoint to fetch ORDER-001 lineage (to compare with `batches.json`).
4. **Confidence threshold** below which a document must go to human review.
5. **Final batch IDs / schemas**, if they differ from the proposals above.

## How to update when contracts change
1. Edit IDs in `data/*.json`. 2. Edit the same IDs in `scripts/generate_sample_pdfs.py`. 3. Run `python scripts/generate_sample_pdfs.py`. 4. Run `python scripts/generate_test_report.py`.
