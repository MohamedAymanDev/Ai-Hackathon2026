"""
Embedding model wrapper — BAAI/bge-large-en-v1.5 (Day 1 choice), loaded once
and shared across the app via `get_embedding_model()`.
"""
from functools import lru_cache

from langchain_community.embeddings import HuggingFaceEmbeddings

from app.config import get_settings


@lru_cache
def get_embedding_model() -> HuggingFaceEmbeddings:
    settings = get_settings()
    return HuggingFaceEmbeddings(model_name=settings.embedding_model_name)
