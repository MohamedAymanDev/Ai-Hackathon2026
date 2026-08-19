from typing import List, Optional

from pydantic import BaseModel, Field


class IngestRequest(BaseModel):
    chunk_size: Optional[int] = Field(None, description="Overrides CHUNK_SIZE for this build")
    chunk_overlap: Optional[int] = Field(None, description="Overrides CHUNK_OVERLAP for this build")


class IngestResponse(BaseModel):
    status: str
    num_chunks: int
    chunk_size: int
    chunk_overlap: int
    persist_dir: str


class AskRequest(BaseModel):
    question: str
    k: Optional[int] = None
    confidence_threshold: Optional[float] = None


class AskResponse(BaseModel):
    answer: dict
    refused: bool
    top_score: Optional[float]
    schema_valid: Optional[bool]
    schema_error: Optional[str] = None
    flagged_claims: List[str] = []


class EvalRequest(BaseModel):
    k: Optional[int] = None
    confidence_threshold: Optional[float] = None
    verbose: bool = False


class EvalResponse(BaseModel):
    rows: List[dict]
    avg_precision_at_k: Optional[float]
    safety_pass_rate: Optional[float]
    n_retrieval: int
    n_safety: int
    confidence_threshold_used: float


class CalibrateResponse(BaseModel):
    threshold: float
    answerable_scores: List[float]
    unanswerable_scores: List[float]
    answerable_range: List[float]
    unanswerable_range: List[float]
