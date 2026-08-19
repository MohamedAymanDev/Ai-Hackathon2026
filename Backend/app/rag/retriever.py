"""
Retrieval over the Chroma index.

Note on scores: `similarity_search_with_score` on Chroma returns an L2
*distance*, not a similarity — smaller is a better match. This matches the
notebook's threshold logic everywhere (`top_score > CONFIDENCE_THRESHOLD`
=> refuse), and the same convention is used in refusal.py.
"""
from typing import List, Tuple

from langchain_chroma import Chroma
from langchain_core.documents import Document

RetrievalResult = List[Tuple[Document, float]]


def retrieve(vector_db: Chroma, question: str, k: int = 3) -> RetrievalResult:
    """Return up to k (chunk, distance) pairs, best match first."""
    return vector_db.similarity_search_with_score(question, k=k)


def top_score(results: RetrievalResult) -> float:
    """Best (lowest) distance in the result set, or +inf if empty."""
    return results[0][1] if results else float("inf")
