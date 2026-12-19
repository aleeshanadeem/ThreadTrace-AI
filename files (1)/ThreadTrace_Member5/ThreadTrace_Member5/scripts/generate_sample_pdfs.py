"""
Generate the fictional sample certificates (PDF) and sample_documents/manifest.json.

Run from the ThreadTrace_Member5 folder:
    python scripts/generate_sample_pdfs.py

Notes
-----
* Every certificate is FICTIONAL and says so in its footer.
* The PDFs contain real, searchable text (reportlab), EXCEPT the single
  low-quality "scan" which is deliberately image-only so the extraction
  service has something genuinely hard to read.
* manifest.json records what was PRINTED on each PDF (ground truth taken
  from the values below) and what a correct compliance check should
  report. It is NOT the output of any extraction service.
* If the team leader changes batch IDs / supplier IDs, edit them here and
  in data/*.json, then re-run this script.
"""
import json
import subprocess
import tempfile
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "sample_documents"

SUPPLIER_NAMES = {
    "SUP-001": "Margalla Spinning Mills (Pvt) Ltd (fictional)",
    "SUP-002": "Ravi Dyeing & Finishing (Pvt) Ltd (fictional)",
    "SUP-003": "Indus Garments Manufacturing Co. (fictional)",
}

TITLES = {
    "SPINNING_MATERIAL": "SPINNING MATERIAL CERTIFICATE",
    "DYEING_PROCESS": "DYEING PROCESS CERTIFICATE",
    "GARMENT_PRODUCTION": "GARMENT PRODUCTION CERTIFICATE",
}

# ---- Document definitions -------------------------------------------------
# "printed" = exactly what appears on the PDF. "stage_fields" = extra lines.
DOCS = [
    {
        "file": "spinning_certificate_valid.pdf",
        "scenario_id": "SCN-VALID-SPN",
        "type": "SPINNING_MATERIAL",
        "authority": "Textile Testing Authority of Pakistan (fictional)",
        "cert_no": "CERT-SPN-2026-0001",
        "supplier_id": "SUP-001",
        "batch_id": "BATCH-YRN-001",
        "issue": "2026-08-26", "expiry": "2027-08-25",
        "material": "Cotton yarn, 30s Ne combed",
        "input_batch": "BATCH-COT-001", "input_qty": "1,000 kg", "output_qty": "950 kg",
        "stage_fields": [("Yarn Count:", "30s Ne"), ("Fibre Content:", "100% cotton")],
        "defect": None,
        "expected_findings": ["VALID"],
    },
    {
        "file": "dyeing_certificate_valid.pdf",
        "scenario_id": "SCN-VALID-DYE",
        "type": "DYEING_PROCESS",
        "authority": "Textile Testing Authority of Pakistan (fictional)",
        "cert_no": "CERT-DYE-2026-0001",
        "supplier_id": "SUP-002",
        "batch_id": "BATCH-FAB-001",
        "issue": "2026-09-14", "expiry": "2027-09-13",
        "material": "Dyed cotton knit fabric, navy blue",
        "input_batch": "BATCH-YRN-001", "input_qty": "950 kg", "output_qty": "900 kg",
        "stage_fields": [("Dye Process:", "Reactive dyeing"), ("Colour:", "Navy blue")],
        "defect": None,
        "expected_findings": ["VALID"],
    },
    {
        "file": "garment_certificate_valid.pdf",
        "scenario_id": "SCN-VALID-GAR",
        "type": "GARMENT_PRODUCTION",
        "authority": "Apparel Quality Council (fictional)",
        "cert_no": "CERT-GAR-2026-0001",
        "supplier_id": "SUP-003",
        "batch_id": "BATCH-GAR-001",
        "issue": "2026-10-20", "expiry": "2027-10-19",
        "material": "Men's round-neck cotton T-shirt, navy blue",
        "input_batch": "BATCH-FAB-001", "input_qty": "850 kg", "output_qty": "3,000 pcs",
        "stage_fields": [("Product:", "Round-neck T-shirt"), ("Fibre Content:", "100% cotton")],
        "defect": None,
        "expected_findings": ["VALID"],
    },
    {
        "file": "problem_dyeing_certificate_expired.pdf",
        "scenario_id": "SCN-EXPIRED",
        "type": "DYEING_PROCESS",
        "authority": "Textile Testing Authority of Pakistan (fictional)",
        "cert_no": "CERT-DYE-2025-0099",
        "supplier_id": "SUP-002",
        "batch_id": "BATCH-FAB-001",
        "issue": "2025-03-01", "expiry": "2026-02-28",
        "material": "Dyed cotton knit fabric, navy blue",
        "input_batch": "BATCH-YRN-001", "input_qty": "950 kg", "output_qty": "900 kg",
        "stage_fields": [("Dye Process:", "Reactive dyeing"), ("Colour:", "Navy blue")],
        "defect": "Certificate expired 2026-02-28, before BATCH-FAB-001 production ended (2026-09-12)",
        "expected_findings": ["EXPIRED_CERTIFICATE"],
    },
    {
        "file": "problem_garment_certificate_supplier_mismatch.pdf",
        "scenario_id": "SCN-SUPPLIER-MISMATCH",
        "type": "GARMENT_PRODUCTION",
        "authority": "Apparel Quality Council (fictional)",
        "cert_no": "CERT-GAR-2026-0002",
        "supplier_id": "SUP-002",   # WRONG: BATCH-GAR-001 belongs to SUP-003
        "supplier_name": "Ravi Dyeing & Finishing (Pvt) Ltd (fictional)",
        "batch_id": "BATCH-GAR-001",
        "issue": "2026-10-20", "expiry": "2027-10-19",
        "material": "Men's round-neck cotton T-shirt, navy blue",
        "input_batch": "BATCH-FAB-001", "input_qty": "850 kg", "output_qty": "3,000 pcs",
        "stage_fields": [("Product:", "Round-neck T-shirt"), ("Fibre Content:", "100% cotton")],
        "defect": "Certificate names SUP-002 but BATCH-GAR-001 was produced by SUP-003",
        "expected_findings": ["SUPPLIER_MISMATCH"],
    },
    {
        "file": "problem_spinning_certificate_batch_mismatch.pdf",
        "scenario_id": "SCN-BATCH-MISMATCH",
        "type": "SPINNING_MATERIAL",
        "authority": "Textile Testing Authority of Pakistan (fictional)",
        "cert_no": "CERT-SPN-2026-0002",
        "supplier_id": "SUP-001",
        "batch_id": "BATCH-YRN-009",   # WRONG: does not exist in data/batches.json
        "issue": "2026-08-26", "expiry": "2027-08-25",
        "material": "Cotton yarn, 30s Ne combed",
        "input_batch": "BATCH-COT-001", "input_qty": "1,000 kg", "output_qty": "950 kg",
        "stage_fields": [("Yarn Count:", "30s Ne"), ("Fibre Content:", "100% cotton")],
        "defect": "Certificate references BATCH-YRN-009, which does not exist; SUP-001's batch is BATCH-YRN-001",
        "expected_findings": ["BATCH_MISMATCH"],
    },
    {
        "file": "problem_garment_certificate_quantity_mismatch.pdf",
        "scenario_id": "SCN-QUANTITY-MISMATCH",
        "type": "GARMENT_PRODUCTION",
        "authority": "Apparel Quality Council (fictional)",
        "cert_no": "CERT-GAR-2026-0003",
        "supplier_id": "SUP-003",
        "batch_id": "BATCH-GAR-001",
        "issue": "2026-10-20", "expiry": "2027-10-19",
        "material": "Men's round-neck cotton T-shirt, navy blue",
        "input_batch": "BATCH-FAB-001", "input_qty": "850 kg", "output_qty": "2,400 pcs",
        "stage_fields": [("Product:", "Round-neck T-shirt"), ("Fibre Content:", "100% cotton")],
        "defect": "Certificate says 2,400 pcs; batch record and ORDER-001 say 3,000 pcs",
        "expected_findings": ["QUANTITY_MISMATCH"],
    },
]

LOW_QUALITY = {
    "file": "problem_spinning_certificate_low_quality_scan.pdf",
    "scenario_id": "SCN-LOW-CONFIDENCE",
    "source": "spinning_certificate_valid.pdf",
    "defect": ("Image-only, blurred, skewed, low-contrast scan of the valid spinning certificate. "
               "NO searchable text on purpose (exception to the searchable-text rule) so that "
               "extraction confidence should be low and the document routed to human review"),
    "expected_findings": ["LOW_CONFIDENCE_HUMAN_REVIEW"],
}


def build_pdf(d: dict) -> None:
    styles = getSampleStyleSheet()
    title = ParagraphStyle("t", parent=styles["Title"], fontSize=17, spaceAfter=4)
    sub = ParagraphStyle("s", parent=styles["Normal"], alignment=1, fontSize=9, textColor=colors.grey)
    body = ParagraphStyle("b", parent=styles["Normal"], fontSize=10, leading=14)
    foot = ParagraphStyle("f", parent=styles["Normal"], fontSize=8, textColor=colors.red, alignment=1)

    name = d.get("supplier_name", SUPPLIER_NAMES[d["supplier_id"]])
    rows = [
        ("Certificate Type:", TITLES[d["type"]].title()),
        ("Certificate Number:", d["cert_no"]),
        ("Issuing Body:", d["authority"]),
        ("Supplier ID:", d["supplier_id"]),
        ("Supplier Name:", name),
        ("Order ID:", "ORDER-001"),
        ("Batch ID:", d["batch_id"]),
        ("Issue Date:", d["issue"]),
        ("Expiry Date:", d["expiry"]),
        ("Material:", d["material"]),
        ("Input Batch ID:", d["input_batch"]),
        ("Input Quantity:", d["input_qty"]),
        ("Output Quantity:", d["output_qty"]),
    ] + d["stage_fields"]

    table = Table(rows, colWidths=[55 * mm, 110 * mm])
    table.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LINEBELOW", (0, 0), (-1, -1), 0.25, colors.lightgrey),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))

    story = [
        Paragraph(TITLES[d["type"]], title),
        Paragraph("Simulated document for ThreadTrace AI hackathon testing", sub),
        Spacer(1, 10 * mm),
        table,
        Spacer(1, 8 * mm),
        Paragraph(
            f"This is to certify that the material described above was processed by "
            f"{name} for the stated batch under {d['cert_no']}.",
            body),
        Spacer(1, 25 * mm),
        Paragraph("Authorised Signatory: ____________________ (fictional)", body),
        Spacer(1, 20 * mm),
        Paragraph("FICTIONAL SAMPLE - FOR SOFTWARE TESTING ONLY - NOT A REAL CERTIFICATE", foot),
    ]
    SimpleDocTemplate(str(OUT / d["file"]), pagesize=A4, title=d["cert_no"],
                      author="ThreadTrace AI (fictional)").build(story)


def build_low_quality_scan(src: Path, dst: Path) -> None:
    """Rasterise the valid spinning PDF, degrade it, save as image-only PDF."""
    import random
    from PIL import Image, ImageEnhance, ImageFilter

    random.seed(7)  # deterministic output
    with tempfile.TemporaryDirectory() as tmp:
        prefix = Path(tmp) / "page"
        subprocess.run(["pdftoppm", "-r", "90", "-png", "-singlefile", str(src), str(prefix)], check=True)
        img = Image.open(f"{prefix}.png").convert("L")
    img = img.rotate(3.0, expand=True, fillcolor=255)
    img = img.filter(ImageFilter.GaussianBlur(1.6))
    img = ImageEnhance.Contrast(img).enhance(0.45)
    px = img.load()
    for _ in range(img.width * img.height // 12):          # speckle noise
        x, y = random.randrange(img.width), random.randrange(img.height)
        px[x, y] = max(0, min(255, px[x, y] + random.randint(-70, 70)))
    img = img.filter(ImageFilter.GaussianBlur(0.6)).convert("RGB")
    img.save(dst, "PDF", resolution=90)


def main() -> None:
    OUT.mkdir(exist_ok=True)
    manifest = {
        "_meta": {
            "schema_version": "0.1-provisional",
            "note": ("'printed' holds what is physically printed on each PDF (ground truth from the "
                     "generator). It is NOT extraction-service output. 'expected_findings' uses "
                     "provisional finding codes - rename once the compliance service defines its own."),
            "finding_codes": ["VALID", "MISSING_CERTIFICATE", "EXPIRED_CERTIFICATE", "SUPPLIER_MISMATCH",
                              "BATCH_MISMATCH", "QUANTITY_MISMATCH", "LOW_CONFIDENCE_HUMAN_REVIEW"],
        },
        "documents": [],
        "submission_scenarios": [
            {"scenario_id": "SCN-ALL-VALID", "description": "Complete valid evidence pack for ORDER-001",
             "files": ["spinning_certificate_valid.pdf", "dyeing_certificate_valid.pdf",
                       "garment_certificate_valid.pdf"],
             "expected_findings": ["VALID"]},
            {"scenario_id": "SCN-MISSING", "description": "SUP-003 has not uploaded its garment certificate",
             "files": ["spinning_certificate_valid.pdf", "dyeing_certificate_valid.pdf"],
             "expected_findings": ["MISSING_CERTIFICATE"],
             "expected_missing": {"supplier_id": "SUP-003", "batch_id": "BATCH-GAR-001",
                                  "certificate_type": "GARMENT_PRODUCTION"}},
        ],
    }
    for d in DOCS:
        build_pdf(d)
        manifest["documents"].append({
            "file": d["file"], "scenario_id": d["scenario_id"], "certificate_type": d["type"],
            "searchable_text": True, "defect": d["defect"],
            "printed": {
                "certificate_number": d["cert_no"], "supplier_id": d["supplier_id"],
                "batch_id": d["batch_id"], "order_id": "ORDER-001",
                "issue_date": d["issue"], "expiry_date": d["expiry"],
                "input_batch_id": d["input_batch"], "input_quantity": d["input_qty"],
                "output_quantity": d["output_qty"],
            },
            "expected_findings": d["expected_findings"],
        })

    build_low_quality_scan(OUT / LOW_QUALITY["source"], OUT / LOW_QUALITY["file"])
    manifest["documents"].append({
        "file": LOW_QUALITY["file"], "scenario_id": LOW_QUALITY["scenario_id"],
        "certificate_type": "SPINNING_MATERIAL", "searchable_text": False,
        "defect": LOW_QUALITY["defect"],
        "printed": {"note": "Same content as spinning_certificate_valid.pdf (CERT-SPN-2026-0001), "
                            "but degraded; do not rely on it being legible"},
        "expected_findings": LOW_QUALITY["expected_findings"],
    })

    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(manifest['documents'])} PDFs and manifest.json to {OUT}")


if __name__ == "__main__":
    main()
