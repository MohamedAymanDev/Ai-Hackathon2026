"""
Calibrate CONFIDENCE_THRESHOLD from a small set of known-answerable vs.
known-unanswerable questions (Day 4, step 1).

Threshold = midpoint between the worst (max) answerable score and the best
(min) unanswerable score, same as the notebook.
"""
from typing import List, Tuple

from langchain_chroma import Chroma

from app.rag.retriever import retrieve, top_score

ANSWERABLE_PROBES = [
    "What exercise programmes are recommended for people with low back pain?",
    "What manual therapy is recommended for people with low back pain?",
    "When should imaging be considered for people with low back pain?",
]

UNANSWERABLE_PROBES = [
    "What is the recommended screening interval for breast cancer?",
    "What is the best treatment for type 2 diabetes?",
]


def _scores_for(vector_db: Chroma, questions: List[str]) -> List[float]:
    scores = []
    for q in questions:
        results = retrieve(vector_db, q, k=1)
        scores.append(top_score(results))
    return scores


def calibrate_threshold(
    vector_db: Chroma,
    answerable: List[str] = ANSWERABLE_PROBES,
    unanswerable: List[str] = UNANSWERABLE_PROBES,
) -> Tuple[float, dict]:
    answerable_scores = _scores_for(vector_db, answerable)
    unanswerable_scores = _scores_for(vector_db, unanswerable)

    threshold = (max(answerable_scores) + min(unanswerable_scores)) / 2

    details = {
        "answerable_scores": answerable_scores,
        "unanswerable_scores": unanswerable_scores,
        "answerable_range": (min(answerable_scores), max(answerable_scores)),
        "unanswerable_range": (min(unanswerable_scores), max(unanswerable_scores)),
        "threshold": threshold,
    }
    return threshold, details
