"""
Shared, lazily-initialised singletons for the API layer: the embedding
model and the Chroma vector store. Both are expensive to create (model
weights / index load), so we build them once per process and reuse them
across requests.
"""
from langchain_chroma import Chroma

from app.config import get_settings
from app.embeddings.model import get_embedding_model
from app.vectorstore.chroma_store import index_exists, load_vector_store

_vector_db: Chroma | None = None


class IndexNotBuiltError(RuntimeError):
    """Raised when /ask or /eval is called before /ingest has ever run."""


def get_vector_db() -> Chroma:
    global _vector_db

    if _vector_db is not None:
        return _vector_db

    settings = get_settings()
    persist_dir = settings.resolve(settings.chroma_persist_dir)

    if not index_exists(persist_dir):
        raise IndexNotBuiltError(
            "No vector index found. Call POST /ingest first "
            "(or run scripts/build_index.py) to build it."
        )

    _vector_db = load_vector_store(get_embedding_model(), persist_dir)
    return _vector_db


def reset_vector_db_cache() -> None:
    """Called after /ingest rebuilds the index, so the next request reloads it."""
    global _vector_db
    _vector_db = None
