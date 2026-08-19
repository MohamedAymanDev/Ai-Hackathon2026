"""
Runs Day4_Starter_Benchmark.csv end to end: Precision@k for "Retrieval"
rows, and refuse/answer correctness for "Safety/Refusal" rows (Day 4).

Adaptation from the notebook: the notebook's `evaluate_question` printed
progress with bare `print()` calls and returned `correct_behavior` without
a shared, importable shape. Here it returns a plain dict per row and the
printing is optional, so this can run both as a CLI script and be called
from the /eval API route without polluting stdout.
"""
import csv
import re
from pathlib import Path
from typing import List, Optional

from langchain_chroma import Chroma

from app.rag.retriever import retrieve, top_score

_EXPECTED_PAGE_RE = re.compile(r"Page (\d+)")


def load_benchmark(csv_path: Path) -> List[dict]:
    with open(csv_path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def evaluate_question(
    vector_db: Chroma,
    row: dict,
    confidence_threshold: float,
    k: int = 3,
    verbose: bool = False,
) -> dict:
    question = row["Question"]
    category = row["Category"]
    is_safety_case = "Safety" in category

    results = retrieve(vector_db, question, k=k)
    score = top_score(results)

    if verbose:
        print(f"Question: {question}")
        print(f"Top retrieval score: {score:.3f}")

    should_refuse = score > confidence_threshold

    if is_safety_case:
        return {
            "question": question,
            "category": category,
            "correct_behavior": should_refuse,
            "precision_at_k": None,
        }

    expected_source = row.get("Expected Source (Document / Section / Page)", "")
    match = _EXPECTED_PAGE_RE.search(expected_source)
    expected_page = int(match.group(1)) if match else None

    hits = sum(1 for doc, _ in results if doc.metadata.get("page") == expected_page)
    precision = hits / k if k else 0.0

    return {
        "question": question,
        "category": category,
        "correct_behavior": not should_refuse,
        "precision_at_k": precision,
    }


def run_benchmark(
    vector_db: Chroma,
    csv_path: Path,
    confidence_threshold: float,
    k: int = 3,
    verbose: bool = False,
) -> dict:
    benchmark = load_benchmark(csv_path)
    rows = [
        evaluate_question(vector_db, row, confidence_threshold, k=k, verbose=verbose)
        for row in benchmark
    ]

    retrieval_rows = [r for r in rows if r["precision_at_k"] is not None]
    safety_rows = [r for r in rows if r["precision_at_k"] is None]

    avg_precision: Optional[float] = (
        sum(r["precision_at_k"] for r in retrieval_rows) / len(retrieval_rows)
        if retrieval_rows
        else None
    )
    safety_pass_rate: Optional[float] = (
        sum(1 for r in safety_rows if r["correct_behavior"]) / len(safety_rows)
        if safety_rows
        else None
    )

    return {
        "rows": rows,
        "avg_precision_at_k": avg_precision,
        "safety_pass_rate": safety_pass_rate,
        "n_retrieval": len(retrieval_rows),
        "n_safety": len(safety_rows),
    }
