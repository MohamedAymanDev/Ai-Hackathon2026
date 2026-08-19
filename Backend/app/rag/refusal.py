"""
Confidence-threshold refusal logic (Day 3, calibrated in Day 4).

Score convention: Chroma's similarity_search_with_score returns an L2
*distance* — smaller means more similar. So "low confidence" = a *large*
top_score, and the refusal rule is:

    refuse  if top_score > confidence_threshold

CONFIDENCE_THRESHOLD default (0.74) comes from app/config.py, but the real
calibrated value is computed by scripts/calibrate_threshold.py as the
midpoint between the worst "answerable" score and the best "unanswerable"
score observed on a small labelled set (Day 4, step 1).
"""
from typing import Optional

from langchain_chroma import Chroma

from app.rag.retriever import retrieve, top_score

REFUSAL_MESSAGE = (
    "I couldn't find enough information in NICE Guideline NG59 to answer this question."
)


def build_refusal_answer(message: str = REFUSAL_MESSAGE) -> dict:
    """
    A refusal answer, built directly by our code — not by the model — and
    therefore intentionally NOT validated against 5Pillars.json (see
    schema_validator.py docstring).
    """
    return {
        "answer": message,
        "claims": [],
        "citations": [],
        "grounded": False,
        "confidence": "low",
    }


def should_refuse(
    vector_db: Chroma,
    question: str,
    k: int,
    confidence_threshold: float,
) -> tuple[bool, Optional[float], list]:
    """
    Retrieves top-k chunks and decides whether to refuse.
    Returns (refuse, top_score_or_None, retrieved_results).
    """
    results = retrieve(vector_db, question, k=k)

    if not results:
        return True, None, results

    score = top_score(results)
    return score > confidence_threshold, score, results
