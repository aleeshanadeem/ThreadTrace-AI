# Demo Scenarios

Each scenario uses fictional data for `ORDER-001`. "Expected" is the intended outcome of a correct system; it is not a recorded result. Fill in "Actual" during the live demo.

| # | Scenario | Upload | Expected | Actual |
|---|---|---|---|---|
| D1 | Clean order | `spinning_certificate_valid.pdf`, `dyeing_certificate_valid.pdf`, `garment_certificate_valid.pdf` | All three extracted correctly; lineage COT -> YRN -> FAB -> GAR complete; order compliant | _(fill in)_ |
| D2 | Missing certificate | Spinning + dyeing only | `MISSING_CERTIFICATE` for SUP-003 / BATCH-GAR-001 | _(fill in)_ |
| D3 | Expired certificate | `problem_dyeing_certificate_expired.pdf` | `EXPIRED_CERTIFICATE` (expired 2026-02-28) | _(fill in)_ |
| D4 | Wrong supplier | `problem_garment_certificate_supplier_mismatch.pdf` | `SUPPLIER_MISMATCH` (SUP-002 vs SUP-003) | _(fill in)_ |
| D5 | Wrong batch | `problem_spinning_certificate_batch_mismatch.pdf` | `BATCH_MISMATCH` (BATCH-YRN-009 unknown) | _(fill in)_ |
| D6 | Quantity mismatch | `problem_garment_certificate_quantity_mismatch.pdf` | `QUANTITY_MISMATCH` (2,400 vs 3,000 pcs) | _(fill in)_ |
| D7 | Low-quality scan | `problem_spinning_certificate_low_quality_scan.pdf` | Low confidence, routed to human review | _(fill in)_ |

Suggested demo order: D1 (everything is green) -> D3 -> D4/D5/D6 (one-line defects) -> D2 -> D7 (human-in-the-loop).
