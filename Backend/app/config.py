"""
Central configuration for the NG59 grounded-RAG backend.

Everything here is read from environment variables / `.env` via
pydantic-settings. No secrets are ever hard-coded — the Day-1 notebook
leaked a plaintext Gemini key (`os.environ["GEMINI_API_KEY"] = "..."` in
Cell 47); this module exists specifically so that mistake can't happen
again in the backend.
"""
from pathlib import Path
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict

# Repo root = two levels up from this file (app/config.py -> app -> backend)
BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # --- Gemini ---
    gemini_api_key: str = ""
    gemini_model: str = "gemini-3-flash-preview"

    # --- Chunking (Day 2 winner: 300 / 60) ---
    chunk_size: int = 300
    chunk_overlap: int = 60

    # --- Retrieval ---
    retrieval_k: int = 3
    confidence_threshold: float = 0.74  # recalibrated by scripts/calibrate_threshold.py

    # --- Paths (relative to BASE_DIR unless absolute) ---
    pdf_path: str = "data/raw/low-back-pain-and-sciatica-in-over-16s.pdf"
    schema_path: str = "schema/5Pillars.json"
    benchmark_csv_path: str = "data/benchmark/Day4_Starter_Benchmark.csv"
    chroma_persist_dir: str = "data/chroma_db"

    # --- Embeddings ---
    embedding_model_name: str = "BAAI/bge-large-en-v1.5"

    def resolve(self, rel_path: str) -> Path:
        p = Path(rel_path)
        return p if p.is_absolute() else (BASE_DIR / p)


@lru_cache
def get_settings() -> Settings:
    return Settings()
