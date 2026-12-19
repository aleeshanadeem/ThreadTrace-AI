
import re

from services.pdf_extractor import extract_pdf_text


DOCUMENT_TYPES = {
    "CERTIFICATE": ["spinning material certificate"],
    "PRODUCTION_RECORD": ["garment production record"],
    "TEST_REPORT": ["laboratory test report", "test report"]
}

FIELD_LABELS = {
    "document_number": ["Document Number"],
    "supplier_id": ["Supplier ID"],
    "supplier_name": ["Supplier Name"],
    "order_id": ["Order ID"],
    "batch_id": ["Batch ID"],
    "issue_date": ["Issue Date"],
    "expiry_date": ["Expiry Date"],
    "production_start_date": ["Production Start Date"],
    "production_end_date": ["Production End Date"],
    "material": ["Material"],
    "product": ["Product"],
    "input_batch_id": ["Input Batch ID"],
    "input_quantity": ["Input Quantity"],
    "output_quantity": ["Output Quantity"],
    "overall_result": ["Overall Result"]
}


def classify_document(text):
    normalized_text = text.lower()

    for document_type, keywords in DOCUMENT_TYPES.items():
        if any(keyword in normalized_text for keyword in keywords):
            return document_type

    return None


def extract_field(text, labels):
    for label in labels:
        pattern = rf"^\s*{re.escape(label)}\s*:\s*(.*?)\s*$"
        match = re.search(
            pattern, text, re.IGNORECASE | re.MULTILINE
        )

        if match:
            return match.group(1).strip()

    return None


def parse_quantity(value):
    if value is None:
        return None, None

    match = re.fullmatch(
        r"\s*([\d,]+(?:\.\d+)?)\s*([A-Za-z]+)\s*",
        value
    )

    if not match:
        return None, None

    number = float(match.group(1).replace(",", ""))

    if number.is_integer():
        number = int(number)

    return number, match.group(2)


def process_document(pdf_path):
    pdf_data = extract_pdf_text(pdf_path)
    text = pdf_data["text"]

    document_type = classify_document(text)

    fields = {}

    for field_name, labels in FIELD_LABELS.items():
        value = extract_field(text, labels)

        source_pages = []

        if value is not None:
            for page in pdf_data["pages"]:
                if extract_field(page["text"], labels) is not None:
                    source_pages.append(page["page"])

        field_data = {
            "value": value,
            "confidence": 0.95 if value is not None else 0.0,
            "source_pages": source_pages
        }

        if field_name in ("input_quantity", "output_quantity"):
            number, unit = parse_quantity(value)
            field_data["numeric_value"] = number
            field_data["unit"] = unit

        fields[field_name] = field_data

    return {
        "file_name": pdf_data["file_name"],
        "document_type": document_type,
        "document_type_confidence": 0.95 if document_type else 0.0,
        "total_pages": pdf_data["total_pages"],
        "extraction_status": pdf_data["extraction_status"],
        "fields": fields
    }

