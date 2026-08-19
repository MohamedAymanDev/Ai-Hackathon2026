"""
Build (or rebuild) the Chroma index from the command line:

    cd backend
    python scripts/build_index.py

Equivalent to calling POST /ingest, but useful for first-time setup or CI
without running the API server.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.config import get_settings  # noqa: E402
from app.embeddings.model import get_embedding_model  # noqa: E402
from app.ingestion.chunker import build_chunks  # noqa: E402
from app.ingestion.loader import load_and_clean_pdf  # noqa: E402
from app.vectorstore.chroma_store import build_vector_store  # noqa: E402


def main() -> None:
    settings = get_settings()

    pdf_path = settings.resolve(settings.pdf_path)
    print(f"Loading + cleaning: {pdf_path}")
    docs = load_and_clean_pdf(pdf_path)

    print(f"Chunking (size={settings.chunk_size}, overlap={settings.chunk_overlap})")
    chunks = build_chunks(docs, settings.chunk_size, settings.chunk_overlap)
    print(f"Produced {len(chunks)} chunks")

    persist_dir = settings.resolve(settings.chroma_persist_dir)
    print(f"Embedding with {settings.embedding_model_name} and persisting to {persist_dir}")
    build_vector_store(chunks, get_embedding_model(), persist_dir=persist_dir)

    print("Done.")


if __name__ == "__main__":
    main()
