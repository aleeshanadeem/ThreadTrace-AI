# Test Report (auto-generated)

- Generated: 2026-12-19 12:15 | Python 3.12.3 | Linux
- Result: **25 passed, 0 failed, 9 skipped**
- `PASS` rows are *fixture* checks only: they prove the sample files contain the intended scenario.
- `SKIPPED` rows are *integration* checks waiting for the team's real API contract. They have **not** been run, so the extraction/compliance services are **untested**.

## Test case summary

| Test ID | Title | Input | Expected output |
|---|---|---|---|
| TC-00 | Data consistency | data/*.json + manifest.json | IDs, lineage and quantities consistent across files |
| TC-01 | Valid certificate extraction | 3 valid certificates | Searchable text; values equal batch records; no defects |
| TC-02 | Missing certificate detection | Submission with no garment certificate | SUP-003 / BATCH-GAR-001 flagged missing |
| TC-03 | Expired certificate detection | CERT-DYE-2025-0099 (expiry 2026-02-28) | Expired before production end 2026-09-12 |
| TC-04 | Incorrect supplier ID detection | Garment certificate printing SUP-002 | Differs from batch supplier SUP-003 |
| TC-05 | Incorrect batch ID detection | Spinning certificate printing BATCH-YRN-009 | Batch not found; real batch is BATCH-YRN-001 |
| TC-06 | Quantity mismatch detection | Garment certificate printing 2,400 pcs | Differs from 3,000 pcs in batch + order |
| TC-07 | Low-confidence -> human review | Image-only blurred scan | No embedded text; service should route to human review |

## Executed results

| Test ID | Test function | Actual output | Status |
|---|---|---|---|
| TC-00 | `test_tc00_json_files_load_and_are_valid` | assertions held | PASS |
| TC-00 | `test_tc00_lineage_links_are_valid` | assertions held | PASS |
| TC-00 | `test_tc00_manifest_files_exist_and_batch_files_exist` | assertions held | PASS |
| TC-00 | `test_tc00_order_and_batch_ids_are_consistent` | assertions held | PASS |
| TC-00 | `test_tc00_quantities_are_physically_consistent` | assertions held | PASS |
| TC-00 | `test_tc00_required_certificates_match_batches` | assertions held | PASS |
| TC-00 | `test_tc00_supplier_ids_are_consistent` | assertions held | PASS |
| TC-01 | `test_tc01_int_service_reports_valid[dyeing_certificate_valid.pdf]` | Integration not configured: fill tests/api_contract.json (base_url + operations.analyze_document) with the tea | SKIPPED |
| TC-01 | `test_tc01_int_service_reports_valid[garment_certificate_valid.pdf]` | Integration not configured: fill tests/api_contract.json (base_url + operations.analyze_document) with the tea | SKIPPED |
| TC-01 | `test_tc01_int_service_reports_valid[spinning_certificate_valid.pdf]` | Integration not configured: fill tests/api_contract.json (base_url + operations.analyze_document) with the tea | SKIPPED |
| TC-01 | `test_tc01_valid_pdf_has_searchable_text[dyeing_certificate_valid.pdf]` | assertions held | PASS |
| TC-01 | `test_tc01_valid_pdf_has_searchable_text[garment_certificate_valid.pdf]` | assertions held | PASS |
| TC-01 | `test_tc01_valid_pdf_has_searchable_text[spinning_certificate_valid.pdf]` | assertions held | PASS |
| TC-01 | `test_tc01_valid_pdf_matches_manifest_and_batch_record[dyeing_certificate_valid.pdf]` | assertions held | PASS |
| TC-01 | `test_tc01_valid_pdf_matches_manifest_and_batch_record[garment_certificate_valid.pdf]` | assertions held | PASS |
| TC-01 | `test_tc01_valid_pdf_matches_manifest_and_batch_record[spinning_certificate_valid.pdf]` | assertions held | PASS |
| TC-02 | `test_tc02_complete_submission_has_nothing_missing` | assertions held | PASS |
| TC-02 | `test_tc02_int_service_reports_missing_certificate` | Order-level evidence check operation is not defined in the API contract yet. | SKIPPED |
| TC-02 | `test_tc02_missing_garment_certificate_is_identified` | assertions held | PASS |
| TC-03 | `test_tc03_expired_certificate_fixture_is_expired` | assertions held | PASS |
| TC-03 | `test_tc03_int_service_reports_expired` | Integration not configured: fill tests/api_contract.json (base_url + operations.analyze_document) with the tea | SKIPPED |
| TC-03 | `test_tc03_valid_dyeing_certificate_is_not_expired` | assertions held | PASS |
| TC-04 | `test_tc04_int_service_reports_supplier_mismatch` | Integration not configured: fill tests/api_contract.json (base_url + operations.analyze_document) with the tea | SKIPPED |
| TC-04 | `test_tc04_supplier_mismatch_fixture_is_mismatched` | assertions held | PASS |
| TC-04 | `test_tc04_valid_garment_certificate_supplier_matches` | assertions held | PASS |
| TC-05 | `test_tc05_batch_mismatch_fixture_references_unknown_batch` | assertions held | PASS |
| TC-05 | `test_tc05_int_service_reports_batch_mismatch` | Integration not configured: fill tests/api_contract.json (base_url + operations.analyze_document) with the tea | SKIPPED |
| TC-05 | `test_tc05_real_batch_for_supplier_is_different` | assertions held | PASS |
| TC-06 | `test_tc06_int_service_reports_quantity_mismatch` | Integration not configured: fill tests/api_contract.json (base_url + operations.analyze_document) with the tea | SKIPPED |
| TC-06 | `test_tc06_quantity_mismatch_fixture_is_mismatched` | assertions held | PASS |
| TC-06 | `test_tc06_valid_certificates_quantities_match_batch_records` | assertions held | PASS |
| TC-07 | `test_tc07_clean_pdf_has_embedded_text_for_contrast` | assertions held | PASS |
| TC-07 | `test_tc07_int_service_routes_scan_to_human_review` | Integration not configured: fill tests/api_contract.json (base_url + operations.analyze_document) with the tea | SKIPPED |
| TC-07 | `test_tc07_scan_has_no_embedded_text` | assertions held | PASS |

## Raw pytest summary

```
25 passed, 9 skipped in 0.63s
```
