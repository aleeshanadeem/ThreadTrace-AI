"""
Shared helpers for the ThreadTrace AI QA package (Member 5).

IMPORTANT - two kinds of checks live in this test suite
-------------------------------------------------------
1. FIXTURE checks (run today, no backend needed).
   They read the sample PDFs with pdfplumber, parse the printed
   "Label: value" lines, and compare them with data/*.json using the small
   `reference_*` functions below. This proves that every sample document
   really contains the defect it is supposed to contain. These functions are a
   QA oracle for OUR fixtures. They are NOT the team's extraction or
   compliance logic and must not be presented as such.

2. INTEGRATION checks (marked `integration`, skipped until configured).
   They call the real ThreadTrace services through `tests/api_contract.json`.
   No endpoint is invented: every operation in that file is `null` until the
   team leader provides the real contract.
"""
import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
DOCS_DIR = ROOT / "sample_documents"
CONTRACT_FILE = Path(__file__).resolve().parent / "api_contract.json"

# Labels printed on every certificate -> keys used by parse_certificate_text()
LABEL_TO_KEY = {
    "Certificate Number": "certificate_number",
    "Supplier ID": "supplier_id",
    "Order ID": "order_id",
    "Batch ID": "batch_id",
    "Issue Date": "issue_date",
    "Expiry Date": "expiry_date",
    "Input Batch ID": "input_batch_id",
    "Input Quantity": "input_quantity",
    "Output Quantity": "output_quantity",
}


# ---------------------------------------------------------------- loading
def load_json(path: Path) -> dict:
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def load_orders() -> dict:
    return load_json(DATA_DIR / "orders.json")


def load_suppliers() -> dict:
    return load_json(DATA_DIR / "suppliers.json")


def load_batches() -> dict:
    return load_json(DATA_DIR / "batches.json")


def load_manifest() -> dict:
    return load_json(DOCS_DIR / "manifest.json")


def batch_by_id(batch_id: str):
    """Return the batch record, or None if the ID does not exist."""
    for b in load_batches()["batches"]:
        if b["batch_id"] == batch_id:
            return b
    return None


def manifest_doc(filename: str) -> dict:
    for d in load_manifest()["documents"]:
        if d["file"] == filename:
            return d
    raise KeyError(f"{filename} not in sample_documents/manifest.json")


# ---------------------------------------------------------------- PDF text
def extract_pdf_text(filename: str) -> str:
    """Return the searchable text of a sample PDF ('' if it has none)."""
    import pdfplumber

    with pdfplumber.open(DOCS_DIR / filename) as pdf:
        return "\n".join((page.extract_text() or "") for page in pdf.pages).strip()


def parse_certificate_text(text: str) -> dict:
    """Parse the 'Label: value' lines of a sample certificate into a dict."""
    found = {}
    for line in text.splitlines():
        m = re.match(r"^([A-Za-z ]+):\s*(.+)$", line.strip())
        if m and m.group(1).strip() in LABEL_TO_KEY:
            found[LABEL_TO_KEY[m.group(1).strip()]] = m.group(2).strip()
    return found


def parse_quantity(text: str):
    """'3,000 pcs' -> (3000.0, 'pcs')."""
    m = re.match(r"^\s*([\d,]+(?:\.\d+)?)\s*([A-Za-z]+)\s*$", text)
    if not m:
        raise ValueError(f"Cannot parse quantity: {text!r}")
    return float(m.group(1).replace(",", "")), m.group(2)


def parsed_certificate(filename: str) -> dict:
    return parse_certificate_text(extract_pdf_text(filename))


# ------------------------------------------- reference rules (fixture oracle)
def reference_is_expired(parsed: dict, batch: dict) -> bool:
    """Expired if expiry_date is before the batch production_end_date (ISO dates compare as text)."""
    return parsed["expiry_date"] < batch["production_end_date"]


def reference_supplier_matches(parsed: dict, batch: dict) -> bool:
    return parsed["supplier_id"] == batch["supplier_id"]


def reference_batch_exists(parsed: dict) -> bool:
    return batch_by_id(parsed["batch_id"]) is not None


def reference_quantity_matches(parsed: dict, batch: dict) -> bool:
    qty, unit = parse_quantity(parsed["output_quantity"])
    return qty == batch["output"]["quantity"] and unit == batch["output"]["unit"]


def reference_missing_certificates(filenames: list) -> list:
    """Required certificates (from orders.json) that no submitted file covers."""
    covered = set()
    for fn in filenames:
        p = parsed_certificate(fn)
        covered.add((p.get("supplier_id"), p.get("batch_id")))
    required = load_orders()["orders"][0]["required_certificates"]
    return [r for r in required if (r["supplier_id"], r["batch_id"]) not in covered]


# ------------------------------------------------- integration (config-driven)
def _dig(obj, dotted_path: str):
    """Follow 'a.b.c' through nested dicts."""
    for part in dotted_path.split("."):
        obj = obj[part]
    return obj


def load_contract() -> dict:
    return load_json(CONTRACT_FILE)


def analyze_document_via_api(filename: str) -> dict:
    """
    Send one sample PDF to the real service described in api_contract.json.

    Skips the calling test (never fails it) while the contract is unfilled.
    Returns {'findings': [codes], 'needs_review': bool|None, 'raw': response_json}.
    """
    contract = load_contract()
    op = contract["operations"]["analyze_document"]
    if not contract.get("base_url") or not op.get("path"):
        pytest.skip("Integration not configured: fill tests/api_contract.json "
                    "(base_url + operations.analyze_document) with the team's real contract.")
    import requests  # only needed for integration runs

    url = contract["base_url"].rstrip("/") + op["path"]
    with open(DOCS_DIR / filename, "rb") as fh:
        resp = requests.request(op.get("method", "POST"), url,
                                files={op["file_field"]: (filename, fh, "application/pdf")},
                                timeout=contract.get("timeout_seconds", 60))
    resp.raise_for_status()
    body = resp.json()
    resp_cfg = op["response"]
    raw_findings = _dig(body, resp_cfg["findings_path"])
    code_map = contract.get("finding_code_map", {})
    findings = [code_map.get(f, f) for f in raw_findings]
    needs_review = _dig(body, resp_cfg["needs_review_path"]) if resp_cfg.get("needs_review_path") else None
    return {"findings": findings, "needs_review": needs_review, "raw": body}
