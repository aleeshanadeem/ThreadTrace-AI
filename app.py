from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.routes import orders, traceability, documents, compliance,audit

app = FastAPI(
    title="ThreadTrace AI",
    description="AI-assisted textile supply chain traceability and evidence review.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(orders.router, prefix="/api/v1")
app.include_router(traceability.router, prefix="/api/v1")
app.include_router(documents.router, prefix="/api/v1")
app.include_router(compliance.router, prefix="/api/v1")
app.include_router(audit.router, prefix="/api/v1")

@app.get("/api/v1/health", tags=["Health"])
def health_check():
    return {"status": "healthy", "project": "ThreadTrace AI"}