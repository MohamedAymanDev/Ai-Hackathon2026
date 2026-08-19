"""
Recompute CONFIDENCE_THRESHOLD for the current index/embedding model
(Day 4, step 1) and print it so you can paste it into .env.

    cd backend
    python scripts/calibrate_threshold.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.config import get_settings  # noqa: E402
from app.embeddings.model import get_embedding_model  # noqa: E402
from app.evaluation.calibration import calibrate_threshold  # noqa: E402
from app.vectorstore.chroma_store import index_exists, load_vector_store  # noqa: E402


def main() -> None:
    settings = get_settings()
    persist_dir = settings.resolve(settings.chroma_persist_dir)

    if not index_exists(persist_dir):
        raise SystemExit("No index found — run scripts/build_index.py first.")

    vector_db = load_vector_store(get_embedding_model(), persist_dir)
    threshold, details = calibrate_threshold(vector_db)

    print(f"Answerable scores:   {details['answerable_scores']}")
    print(f"Unanswerable scores: {details['unanswerable_scores']}")
    print(f"Answerable range:    {details['answerable_range']}")
    print(f"Unanswerable range:  {details['unanswerable_range']}")
    print(f"\nCalibrated CONFIDENCE_THRESHOLD = {threshold:.3f}")
    print("Paste this into your .env as CONFIDENCE_THRESHOLD=<value>")


if __name__ == "__main__":
    main()
