from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router

app = FastAPI(
    title="NG59 Grounded RAG API",
    description=(
        "Grounded question-answering over NICE Guideline NG59 "
        "(low back pain and sciatica), with schema-validated citations, "
        "confidence-based refusal, and unsupported-claim detection."
    ),
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten this before deploying anywhere real
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)


@app.get("/")
def root() -> dict:
    return {
        "service": "ng59-grounded-rag",
        "docs": "/docs",
        "endpoints": ["/health", "/ingest", "/ask", "/eval", "/eval/calibrate"],
    }
