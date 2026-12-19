"""
Run the test suite and write documentation/test_report.md from the REAL pytest results.
Nothing in the report is typed by hand: statuses and actual outputs come from pytest's JUnit XML.

    python scripts/generate_test_report.py
"""
import datetime
import platform
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

CASES = {  # Test ID -> (title, input, expected)
    "tc00": ("Data consistency", "data/*.json + manifest.json", "IDs, lineage and quantities consistent across files"),
    "tc01": ("Valid certificate extraction", "3 valid certificates", "Searchable text; values equal batch records; no defects"),
    "tc02": ("Missing certificate detection", "Submission with no garment certificate", "SUP-003 / BATCH-GAR-001 flagged missing"),
    "tc03": ("Expired certificate detection", "CERT-DYE-2025-0099 (expiry 2026-02-28)", "Expired before production end 2026-09-12"),
    "tc04": ("Incorrect supplier ID detection", "Garment certificate printing SUP-002", "Differs from batch supplier SUP-003"),
    "tc05": ("Incorrect batch ID detection", "Spinning certificate printing BATCH-YRN-009", "Batch not found; real batch is BATCH-YRN-001"),
    "tc06": ("Quantity mismatch detection", "Garment certificate printing 2,400 pcs", "Differs from 3,000 pcs in batch + order"),
    "tc07": ("Low-confidence -> human review", "Image-only blurred scan", "No embedded text; service should route to human review"),
}


def main() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        xml_path = Path(tmp) / "r.xml"
        proc = subprocess.run([sys.executable, "-m", "pytest", "-q", f"--junitxml={xml_path}"],
                              cwd=ROOT, capture_output=True, text=True)
        tree = ET.parse(xml_path)
    rows, counts = [], {"PASS": 0, "FAIL": 0, "SKIPPED": 0}
    for tc in tree.iter("testcase"):
        name = tc.get("name")
        tcid = name.split("_")[1].upper()          # test_tc03_... -> TC03
        if tc.find("skipped") is not None:
            status, actual = "SKIPPED", (tc.find("skipped").get("message") or "")[:110]
        elif tc.find("failure") is not None or tc.find("error") is not None:
            status, actual = "FAIL", "see pytest output"
        else:
            status, actual = "PASS", "assertions held"
        counts[status] += 1
        rows.append((tcid, name, status, actual))
    rows.sort()

    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    out = [
        "# Test Report (auto-generated)", "",
        f"- Generated: {now} | Python {platform.python_version()} | {platform.system()}",
        f"- Result: **{counts['PASS']} passed, {counts['FAIL']} failed, {counts['SKIPPED']} skipped**",
        "- `PASS` rows are *fixture* checks only: they prove the sample files contain the intended scenario.",
        "- `SKIPPED` rows are *integration* checks waiting for the team's real API contract. "
        "They have **not** been run, so the extraction/compliance services are **untested**.", "",
        "## Test case summary", "",
        "| Test ID | Title | Input | Expected output |", "|---|---|---|---|",
    ]
    for k, (t, i, e) in CASES.items():
        out.append(f"| {k.upper().replace('TC', 'TC-')} | {t} | {i} | {e} |")
    out += ["", "## Executed results", "", "| Test ID | Test function | Actual output | Status |", "|---|---|---|---|"]
    for tcid, name, status, actual in rows:
        out.append(f"| {tcid[:2]}-{tcid[2:]} | `{name}` | {actual} | {status} |")
    out += ["", "## Raw pytest summary", "", "```", proc.stdout.strip().splitlines()[-1], "```", ""]
    (ROOT / "documentation" / "test_report.md").write_text("\n".join(out), encoding="utf-8")
    (ROOT / "documentation" / "last_pytest_output.txt").write_text(
        subprocess.run([sys.executable, "-m", "pytest", "-v", "-rs"], cwd=ROOT, capture_output=True, text=True).stdout,
        encoding="utf-8")
    print(f"Report written: {counts}")
    return proc.returncode


if __name__ == "__main__":
    raise SystemExit(main())
