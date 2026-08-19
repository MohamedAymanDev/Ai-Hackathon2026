# main.py

from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.routes import router


# ============================================================
# Paths
# ============================================================

# main.py:
# Ai-Hackathon2026/Backend/app/main.py
#
# Project root:
# Ai-Hackathon2026/

PROJECT_ROOT = Path(__file__).resolve().parents[2]

FRONTEND_DIR = PROJECT_ROOT / "Frontend"
INDEX_FILE = FRONTEND_DIR / "index.html"


# ============================================================
# FastAPI App
# ============================================================

app = FastAPI(
    title="NG59 Grounded RAG API",
    description=(
        "Grounded question-answering over NICE Guideline NG59 "
        "(low back pain and sciatica), with schema-validated citations, "
        "confidence-based refusal, and unsupported-claim detection."
    ),
    version="0.1.0",
)


# ============================================================
# CORS
# ============================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================
# API Routes
# ============================================================

app.include_router(router)


# ============================================================
# Frontend
# ============================================================

if not FRONTEND_DIR.exists():
    raise RuntimeError(
        f"Frontend directory not found: {FRONTEND_DIR}"
    )

if not INDEX_FILE.exists():
    raise RuntimeError(
        f"Frontend index.html not found: {INDEX_FILE}"
    )


# ============================================================
# Serve Frontend
# ============================================================

@app.get("/")
def root():
    return FileResponse(INDEX_FILE)


# Serve frontend files:
# /app.js
# /styles.css
# /data/benchmark.json
# /data/chunks.json

app.mount(
    "/",
    StaticFiles(
        directory=FRONTEND_DIR,
        html=True,
    ),
    name="frontend",
)