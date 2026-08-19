"""
End-to-end pipeline used directly by the API (app/api/routes.py).

retrieve -> refuse (low confidence) OR generate -> schema-validate
(generated answers only) -> unsupported-claim check (safety net, non-blocking)
"""
from dataclasses import dataclass, field
from typing import List, Optional

from langchain_chroma import Chroma

from app.config import get_settings
from app.rag.claim_check import check_unsupported_claims
from app.rag.generator import GenerationError, generate_answer
from app.rag.prompt_builder import build_context, build_prompt
from app.rag.refusal import build_refusal_answer, should_refuse
from app.rag.schema_validator import validate_answer


@dataclass
class PipelineResult:
    answer: dict
    refused: bool
    top_score: Optional[float]
    schema_valid: Optional[bool]  # None when refused (validation is skipped)
    schema_error: Optional[str] = None
    flagged_claims: List[str] = field(default_factory=list)


def answer_question(
    vector_db: Chroma,
    question: str,
    k: Optional[int] = None,
    confidence_threshold: Optional[float] = None,
) -> PipelineResult:
    settings = get_settings()
    k = k if k is not None else settings.retrieval_k
    confidence_threshold = (
        confidence_threshold if confidence_threshold is not None else settings.confidence_threshold
    )

    refuse, score, results = should_refuse(vector_db, question, k, confidence_threshold)

    if refuse:
        return PipelineResult(
            answer=build_refusal_answer(),
            refused=True,
            top_score=score,
            schema_valid=None,
        )

    context = build_context(results)
    prompt = build_prompt(question, context)

    try:
        answer = generate_answer(prompt)
    except GenerationError:
        # Model failed to produce parseable JSON — fail safe with a refusal
        # rather than surfacing a broken payload to the caller.
        return PipelineResult(
            answer=build_refusal_answer(
                "The model's response could not be parsed. Please try again."
            ),
            refused=True,
            top_score=score,
            schema_valid=None,
        )

    is_valid, error = validate_answer(answer)

    evidence_text = "\n\n".join(chunk.page_content for chunk, _ in results)
    flagged = check_unsupported_claims(answer, evidence_text)

    return PipelineResult(
        answer=answer,
        refused=False,
        top_score=score,
        schema_valid=is_valid,
        schema_error=error,
        flagged_claims=flagged,
    )
