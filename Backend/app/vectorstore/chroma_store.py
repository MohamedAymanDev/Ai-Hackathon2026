"""
Chroma persistence — a local, on-disk vector store (same as the notebook),
persisted under `data/chroma_db/` so it survives process restarts instead of
being rebuilt from scratch every time the API starts.
"""
from pathlib import Path
from typing import List, Optional

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings

from app.config import get_settings

_COLLECTION_NAME = "ng59_chunks"


def build_vector_store(
    chunks: List[Document],
    embedding_model: Embeddings,
    persist_dir: Optional[Path] = None,
) -> Chroma:
    """Create (or overwrite) the persistent Chroma index from scratch."""
    settings = get_settings()
    persist_dir = persist_dir or settings.resolve(settings.chroma_persist_dir)
    persist_dir.mkdir(parents=True, exist_ok=True)

    return Chroma.from_documents(
        documents=chunks,
        embedding=embedding_model,
        collection_name=_COLLECTION_NAME,
        persist_directory=str(persist_dir),
    )


def load_vector_store(
    embedding_model: Embeddings,
    persist_dir: Optional[Path] = None,
) -> Chroma:
    """Load an already-built index without re-embedding anything."""
    settings = get_settings()
    persist_dir = persist_dir or settings.resolve(settings.chroma_persist_dir)

    return Chroma(
        collection_name=_COLLECTION_NAME,
        embedding_function=embedding_model,
        persist_directory=str(persist_dir),
    )


def index_exists(persist_dir: Optional[Path] = None) -> bool:
    settings = get_settings()
    persist_dir = persist_dir or settings.resolve(settings.chroma_persist_dir)
    return persist_dir.exists() and any(persist_dir.iterdir())
