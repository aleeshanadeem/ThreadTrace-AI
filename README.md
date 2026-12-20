# ThreadTrace AI
## Agentic Textile Supply Chain Traceability & Export Evidence Review

**Follow the Evidence. Trace the Supply Chain.**
 
**Team Leader:** Aleesha Nadeem  
**Project Type:** University / Generative & Agentic AI Hackathon MVP

---

## ⚠️ Important Disclaimer

ThreadTrace AI is a simulated hackathon MVP.

All suppliers, buyers, batches, documents, requirements, thresholds, and sample scenarios used in the mock dataset are fictional.

Nothing in this project represents an official legal, regulatory, or certification standard. No output should be interpreted as an official compliance claim, legal determination, or certification.

The application is designed to assist with evidence organization, traceability review, and identification of potential evidence gaps. Final decisions require human review.

---

## 1. Project Overview

ThreadTrace AI is an AI-assisted textile supply-chain traceability and export evidence review system.

Textile export evidence may be distributed across multiple suppliers, batches, certificates, production records, and laboratory reports. Manually checking these records can be time-consuming and can make missing or mismatched evidence difficult to identify.

ThreadTrace AI brings the simulated export order, supplier information, batch lineage, document evidence, compliance findings, and exceptions into a structured workspace.

The project combines a React frontend, FastAPI backend, modular AI agents, mock datasets, sample PDF documents, and validation tests.

### Core Capabilities

- Export order overview
- Supplier and batch information
- PDF document upload interface
- Structured document extraction
- Textile batch lineage visualization
- Evidence and requirement checks
- Exception and human-review visibility
- Supplier follow-up draft workflow
- Consolidated audit/evidence summary

### Demonstration Scenario

The MVP focuses on one fictional export order:

**ORDER-001**
- Product: Men's woven cotton shirt, navy blue
- Quantity: 3,000 pieces
- Destination: Germany
- Buyer: Nordic Basics GmbH — fictional

Supply-chain journey:

Cotton → Spinning → Weaving → Dyeing → Garment Production → Export

---

## 2. Problem Statement

Textile export operations involve evidence from different production stages and suppliers.

Common challenges include:

- Manual verification of supplier documentation
- Difficult batch-to-batch traceability
- Missing or mismatched evidence
- Quantity and supplier inconsistencies
- Time-consuming evidence review
- Limited visibility into documentation exceptions

ThreadTrace AI aims to support a more structured and transparent evidence review workflow.

---

## 3. Solution

ThreadTrace AI provides a centralized workspace to organize the simulated export order and its evidence.

The application is designed to support:

1. Document extraction
2. Batch lineage validation
3. Evidence requirement checks
4. Exception identification
5. Human review
6. Audit/evidence summary generation

The system assists reviewers; it does not replace human decision-making or provide official certification.

---

## 4. AI Agent Architecture

### Document Agent

Processes supported PDF documents and extracts structured fields such as:

- Document type
- Supplier ID
- Batch ID
- Order ID, where available
- Quantity and unit
- Dates
- Test result, where available
- Confidence and source references, where supported

### Traceability Agent

Validates the simulated batch lineage across:

- Cotton
- Spinning
- Weaving
- Dyeing
- Garment production

It checks batch relationships, supplier responsibility, quantity continuity, and potential lineage issues.

### Compliance Agent

Evaluates available evidence against configurable mock requirements.

Potential findings include:

- MISSING_DOCUMENT
- EXPIRED_DOCUMENT
- SUPPLIER_MISMATCH
- BATCH_MISMATCH
- QUANTITY_MISMATCH
- TEST_FAILED
- LOW_CONFIDENCE_HUMAN_REVIEW
- LINEAGE_BROKEN

These rules and thresholds are provisional mock assumptions, not official standards.

### Audit Agent

Consolidates the evidence review findings, traceability status, compliance status, exceptions, and human-review indicators into a structured summary.

### Supplier Follow-up Agent

Can prepare draft messages requesting missing or corrected evidence.

External communication should require human review and approval.

### Orchestrator

Coordinates the relevant agents and services for the order review workflow.

The exact execution sequence and available actions depend on the implemented backend integration.

---

## 5. Application Features

### Dashboard

Provides an overview of the export evidence workspace.

### Export Orders

Displays order information, product details, suppliers, and related batches.

### Document Upload

Provides an interface for uploading supported PDF evidence.

### Traceability

Visualizes the material journey and associated batch information.

### Compliance

Displays the evidence checklist, findings, and review indicators.

### Exceptions / Agent Activity

Provides visibility into evidence gaps, mismatches, and follow-up drafts.

### Audit Summary

Provides a consolidated view of the evidence review, where implemented.

---

## 6. Technology Stack

### Frontend
- React
- Vite

### Backend
- Python
- FastAPI

### Document Processing
- pdfplumber
- Regex-based field extraction

### Data
- JSON mock datasets
- Sample PDF documents

### Testing
- pytest
- Mock-data validation scenarios

### Deployment and Version Control
- Netlify — frontend deployment
- GitHub — source code and collaboration

---

## 7. Project Structure

```text
ThreadTrace-AI/
│
├── app.py
├── requirements.txt
├── README.md
├── .env.example
├── .gitignore
│
├── agents/
│   ├── document_agent.py
│   ├── traceability_agent.py
│   ├── compliance_agent.py
│   ├── audit_agent.py
│   ├── supplier_followup_agent.py
│   └── orchestrator.py
│
├── api/
│   └── routes/
│       ├── orders.py
│       ├── documents.py
│       ├── traceability.py
│       ├── compliance.py
│       ├── workflow.py
│       └── reports.py
│
├── schemas/
│   ├── order.py
│   ├── document.py
│   ├── traceability.py
│   ├── compliance.py
│   └── workflow.py
│
├── services/
│   ├── batch_validator.py
│   ├── evidence_matcher.py
│   ├── pdf_extractor.py
│   ├── report_generator.py
│   └── audit_service.py
│
├── data/
│   ├── suppliers.json
│   ├── orders.json
│   ├── batches.json
│   ├── requirements.json
│   └── uploads/
│
├── sample_documents/
│   ├── certificate_01.pdf
│   ├── production_record_01.pdf
│   └── test_report_01.pdf
│
├── tests/
│   ├── test_validation.py
│   ├── test_api.py
│   └── test_integration.py
│
├── frontend/
│   ├── package.json
│   ├── index.html
│   └── src/
│       ├── components/
│       ├── pages/
│       └── services/
│
└── ui/
    └── Existing Python UI modules, if retained
```

Note: This structure represents the project modules. Files and endpoints may evolve during integration. Refer to the repository for the current implementation.

---

## 8. Mock Dataset

### Suppliers

The mock scenario uses three fictional suppliers.

| Supplier ID | Supplier | Responsible Stages |
|---|---|---|
| SUP-001 | Margalla Spinning Mills | Spinning and Weaving |
| SUP-002 | Ravi Dyeing & Finishing | Dyeing |
| SUP-003 | Indus Garments | Garment Production |

SUP-001 is treated as a composite spinning and weaving mill in the simulated scenario.

### Batch Lineage

| Stage | Batch ID | Supplier | Output |
|---|---|---|---|
| Cotton | COT-001 | Raw material | 1,000 kg |
| Spinning | BATCH-YRN-001 | SUP-001 | 950 kg |
| Weaving | BATCH-WVN-001 | SUP-001 | 920 kg |
| Dyeing | BATCH-DYE-001 | SUP-002 | 900 kg |
| Garment | BATCH-GAR-001 | SUP-003 | 3,000 pcs |

### Quantity Assumptions

The simulated material flow is:

1,000 kg cotton → 950 kg yarn → 920 kg grey fabric → 900 kg dyed fabric → 3,000 shirts

The garment batch consumes 850 kg of dyed fabric. The remaining 50 kg is recorded as unused leftover/process loss and is not shipped.

This is a simplified demo scenario and does not represent a validated industrial mass-balance model.

---

## 9. Sample Documents

The project contains three fictional sample PDF documents.

### certificate_01.pdf

Spinning Material Certificate.

- Supplier: SUP-001
- Batch: BATCH-YRN-001

### production_record_01.pdf

Garment Production Record.

- Supplier: SUP-003
- Batch: BATCH-GAR-001

### test_report_01.pdf

Laboratory Test Report.

- Supplier: SUP-002
- Batch: BATCH-DYE-001

These PDFs are sample evidence for the hackathon scenario.

---

## 10. Requirements and Validation Assumptions

The mock requirements are defined in:

`data/requirements.json`

### Provisional Rules

- `confidence_threshold = 0.75`
- `quantity_tolerance_percent = 0`
- Document expiry is evaluated against the batch `production_end_date`.
- No findings may produce a PASS decision.
- Low confidence should trigger human review rather than automatic rejection.
- Other findings may produce a provisional FAIL decision.

These assumptions are configurable and provisional. They are not official legal, regulatory, or certification requirements.

---

## 11. Installation and Setup

### Prerequisites

- Python 3.10+
- Node.js and npm
- Git

### Clone the Repository

```bash
git clone https://github.com/aleeshanadeem/ThreadTrace-AI.git
cd ThreadTrace-AI
```

### Backend Setup

Create a virtual environment:

```bash
python -m venv .venv
```

Activate on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Activate on Linux/macOS:

```bash
source .venv/bin/activate
```

Install backend dependencies:

```bash
python -m pip install -r requirements.txt
```

### Run the Backend

From the project root:

```bash
uvicorn app:app --reload
```

Backend local URL:

http://127.0.0.1:8000

FastAPI Swagger documentation:

http://127.0.0.1:8000/docs

Note: Actual endpoint availability depends on the current backend implementation.

### Frontend Setup

Open a separate terminal:

```bash
cd frontend
npm install
npm run dev
```

Vite will display the local frontend URL in the terminal, commonly:

http://localhost:5173

The frontend API configuration must point to the appropriate backend URL.

---

## 12. How to Run the Tests

### Run All Pytest Tests

From the project root:

```bash
pytest -v
```

### Run Mock-Data Validation Tests

```bash
pytest tests/test_validation.py -v
```

### Run Lineage Validation Tests

```bash
pytest tests/test_validation.py -k tc09 -v
```

### Latest Reported Mock-Data Validation Result

**35 passed in 1.38 seconds**

This result refers to the Member 5 mock-data validation test execution on the final files.

It does not establish that every live API, frontend interaction, or integrated agent workflow has been tested.

---

## 13. Mock-Data Test Scenarios

| Test ID | Scenario | Expected Finding |
|---|---|---|
| TC-00 | Mock-data consistency | All consistent |
| TC-10 | PDF and JSON consistency | All consistent |
| TC-01 | Valid document / valid order | PASS |
| TC-02 | Missing required document | MISSING_DOCUMENT |
| TC-03 | Expired certificate or test report | EXPIRED_DOCUMENT |
| TC-04 | Supplier mismatch | SUPPLIER_MISMATCH |
| TC-05 | Batch mismatch | BATCH_MISMATCH |
| TC-06 | Quantity or unit mismatch | QUANTITY_MISMATCH |
| TC-07 | Low extraction confidence | HUMAN_REVIEW |
| TC-08 | Failed laboratory test | TEST_FAILED |
| TC-09 | Broken batch lineage | LINEAGE_BROKEN |

### How the Mock Tests Work

The validation tests parse the sample PDFs and, for faulty-document scenarios, modify one field in memory.

The reference rules in `validate_document()`, `validate_lineage()`, and `decide()` implement a small validation model based on the mock requirements.

These tests verify the consistency of the mock data and reference rules.

They do not call the live API or prove that the actual Document Agent, Compliance Agent, or deployed frontend behaves identically.

---

## 14. Limitations

- The project uses fictional suppliers, buyers, orders, batches, and documents.
- Only three sample PDFs are included, and all are valid sample documents.
- Faulty documents are simulated inside the validation tests.
- Cotton and weaving batches do not have sample documents.
- OCR for scanned/image-only PDFs may not be supported.
- Confidence values may be heuristic rather than calibrated probabilities.
- The mock requirements and thresholds are provisional.
- The validation tests do not verify live backend integration.
- Frontend deployment and backend deployment may be separate.
- Human review is required for uncertain evidence.
- The system is not an official legal, regulatory, or certification authority.

---

## 15. Future Scope

Potential future enhancements include:

- OCR for scanned documents
- Multi-order and multi-supplier support
- Advanced document matching and semantic search
- Secure evidence storage
- ERP integration
- Improved confidence calibration
- Human approval and audit logging enhancements
- Production deployment with access control
- Advanced evidence visualization

These are future possibilities and should not be interpreted as completed capabilities.

---

## 16. Project Links

### Application

Frontend:

https://eclectic-panda-3ace41.netlify.app/

### GitHub Repository

https://github.com/aleeshanadeem/ThreadTrace-AI






---

## 17. Team 

### Team Leader

**Aleesha Nadeem**

Project leadership, architecture, backend integration, coordination, testing, and final presentation.

### Team Members

- **Zumer Aisha Khalid** — Document Extraction Agent
- **Noor Fatima** — Traceability Agent
- **Quratulain** — Compliance Agent
- **Munibah Imran** — React Frontend and UI
- **Ahmad Arif** — Mock Data, Sample Documents, and Validation Tests

Team contributions are based on the assigned project responsibilities.

---

## 18. Acknowledgment

ThreadTrace AI was developed by Team 2ANK as a university hackathon MVP to explore AI-assisted textile supply-chain traceability and export evidence review.

We acknowledge the collaborative effort of our team members in developing the application, agents, frontend, mock data, validation tests, and project documentation.

---

**Team Leader: Aleesha Nadeem**

ThreadTrace AI

“Follow the Evidence. Trace the Supply Chain.”
