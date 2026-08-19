from fastapi import APIRouter, HTTPException

from app.api.deps import IndexNotBuiltError, get_vector_db, reset_vector_db_cache
from app.api.schemas import (
    AskRequest,
    AskResponse,
    CalibrateResponse,
    EvalRequest,
    EvalResponse,
    IngestRequest,
    IngestResponse,
)
from app.config import get_settings
from app.embeddings.model import get_embedding_model
from app.evaluation.benchmark_runner import run_benchmark
from app.evaluation.calibration import calibrate_threshold
from app.ingestion.chunker import build_chunks
from app.ingestion.loader import load_and_clean_pdf
from app.rag.pipeline import answer_question
from app.vectorstore.chroma_store import build_vector_store

router = APIRouter()


@router.get("/health")
def health() -> dict:
    return {"status": "ok"}


@router.post("/ingest", response_model=IngestResponse)
def ingest(req: IngestRequest) -> IngestResponse:
    """
    Builds (or rebuilds) the Chroma index from the NG59 PDF:
    load -> clean -> chunk -> assign chunk_id/section/page -> embed -> persist.
    """
    settings = get_settings()
    chunk_size = req.chunk_size or settings.chunk_size
    chunk_overlap = req.chunk_overlap or settings.chunk_overlap

    pdf_path = settings.resolve(settings.pdf_path)
    if not pdf_path.exists():
        raise HTTPException(status_code=404, detail=f"PDF not found at {pdf_path}")

    docs = load_and_clean_pdf(pdf_path)
    chunks = build_chunks(docs, chunk_size=chunk_size, chunk_overlap=chunk_overlap)

    persist_dir = settings.resolve(settings.chroma_persist_dir)
    build_vector_store(chunks, get_embedding_model(), persist_dir=persist_dir)
    reset_vector_db_cache()

    return IngestResponse(
        status="ok",
        num_chunks=len(chunks),
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        persist_dir=str(persist_dir),
    )


@router.post("/ask", response_model=AskResponse)
def ask(req: AskRequest) -> AskResponse:
    try:
        vector_db = get_vector_db()
    except IndexNotBuiltError as e:
        raise HTTPException(status_code=409, detail=str(e)) from e

    result = answer_question(
        vector_db,
        req.question,
        k=req.k,
        confidence_threshold=req.confidence_threshold,
    )

    return AskResponse(
        answer=result.answer,
        refused=result.refused,
        top_score=result.top_score,
        schema_valid=result.schema_valid,
        schema_error=result.schema_error,
        flagged_claims=result.flagged_claims,
    )


@router.post("/eval", response_model=EvalResponse)
def eval_benchmark(req: EvalRequest) -> EvalResponse:
    settings = get_settings()
    try:
        vector_db = get_vector_db()
    except IndexNotBuiltError as e:
        raise HTTPException(status_code=409, detail=str(e)) from e

    csv_path = settings.resolve(settings.benchmark_csv_path)
    if not csv_path.exists():
        raise HTTPException(status_code=404, detail=f"Benchmark CSV not found at {csv_path}")

    threshold = req.confidence_threshold or settings.confidence_threshold
    k = req.k or settings.retrieval_k

    result = run_benchmark(vector_db, csv_path, threshold, k=k, verbose=req.verbose)

    return EvalResponse(
        **result,
        confidence_threshold_used=threshold,
    )


@router.get("/eval/calibrate", response_model=CalibrateResponse)
def eval_calibrate() -> CalibrateResponse:
    try:
        vector_db = get_vector_db()
    except IndexNotBuiltError as e:
        raise HTTPException(status_code=409, detail=str(e)) from e

    threshold, details = calibrate_threshold(vector_db)

    return CalibrateResponse(
        threshold=threshold,
        answerable_scores=details["answerable_scores"],
        unanswerable_scores=details["unanswerable_scores"],
        answerable_range=list(details["answerable_range"]),
        unanswerable_range=list(details["unanswerable_range"]),
    )
