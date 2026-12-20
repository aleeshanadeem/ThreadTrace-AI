"""Evidence matcher for ThreadTrace AI.

Matches submitted documents (Member 1 output) to the required-evidence
checklist in data/requirements.json. Simulated validation for the hackathon
MVP, not legal certification.
"""


def build_type_codes(document_types):
    """{'certificate': 'CERTIFICATE', 'spinning material certificate': ...}"""
    codes = {}
    for code, name in (document_types or {}).items():
        codes[code.lower()] = code
        codes[name.lower()] = code
    return codes


def normalize_type(raw_type, type_codes=None):
    """Return the document type code (e.g. TEST_REPORT), or None if unknown."""
    if raw_type in (None, ""):
        return None
    text = str(raw_type).strip()
    return (type_codes or {}).get(text.lower(), text.upper())


def get_field_value(doc, name):
    """Value of doc['fields'][name]['value'], or None if missing or null."""
    fields = doc.get("fields")
    field = fields.get(name) if isinstance(fields, dict) else None
    if not isinstance(field, dict):
        return None
    value = field.get("value")
    return None if value in (None, "") else value


def match_documents(documents, required_documents, type_codes=None):
    """Check every required document is submitted for the right batch.

    A required document counts as submitted when a document of the same type
    refers to the same batch. A missing document is never treated as passed.
    """
    matched = []
    missing = []
    for req in required_documents:
        found = None
        for doc in documents:
            same_type = normalize_type(doc.get("document_type"), type_codes) \
                == req["document_type"]
            same_batch = get_field_value(doc, "batch_id") == req["batch_id"]
            if same_type and same_batch:
                found = doc
                break
        if found is None:
            missing.append(dict(req))
        else:
            name = found.get("file_name") or found.get("filename")
            matched.append({"requirement": dict(req), "document": name})
    return {"matched": matched, "missing": missing}