# Deliverables Checklist

Legend: [x] done and verified here, [~] done but waiting on teammates, [ ] not possible yet.

## Complete
- [x] `data/orders.json`, `suppliers.json`, `batches.json` (valid JSON; IDs cross-checked by TC-00)
- [x] 3 valid sample PDFs with searchable text (spinning, dyeing, garment)
- [x] 5 problem PDFs: expired, supplier mismatch, batch mismatch, quantity mismatch, low-quality scan
- [x] `sample_documents/manifest.json` (printed values + intended findings)
- [x] 7 test files named in the brief + `test_low_confidence_review.py` + `test_data_consistency.py`
- [x] Fixture tests executed: 25 passed, 0 failed (see `test_report.md`)
- [x] README.md, assumptions, demo scenarios, GitHub instructions
- [x] Screenshots: PDF previews and real test-run terminal capture

## Waiting on backend / team integration
- [~] 9 integration tests are SKIPPED (never executed): need real endpoints in `tests/api_contract.json`
- [~] Order-level missing-evidence check via the compliance service (no operation defined yet)
- [~] Confirm final batch IDs and schemas with the team leader
- [~] Confirm finding codes and the low-confidence threshold
- [ ] UI screenshots of the React frontend (frontend not available to Member 5 yet; see `screenshots/SCREENSHOT_GUIDE.md`)
- [ ] "Actual" column of `demo_scenarios.md` (filled during the live demo)
