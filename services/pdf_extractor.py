
from pathlib import Path
import pdfplumber


def extract_pdf_text(pdf_path):
    """
    Extract text from all pages of a PDF.

    Returns extracted text, page references and extraction status.
    """

    path = Path(pdf_path)

    if not path.exists():
        raise FileNotFoundError(f"PDF not found: {path}")

    pages = []
    full_text = []

    with pdfplumber.open(path) as pdf:
        for page_number, page in enumerate(pdf.pages, start=1):
            text = page.extract_text() or ""

            pages.append({
                "page": page_number,
                "text": text
            })

            full_text.append(text)

    combined_text = "\n".join(full_text)

    return {
        "file_name": path.name,
        "total_pages": len(pages),
        "text": combined_text,
        "pages": pages,
        "extraction_status": (
            "SUCCESS" if combined_text.strip() else "NO_TEXT_FOUND"
        )
    }
