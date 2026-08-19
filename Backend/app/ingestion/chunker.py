"""
Chunking + metadata assignment (Day 1, refined in Day 2).

Day 2 compared chunk_size/chunk_overlap = 600/120 vs 300/60 against 3
manually-labelled evaluation questions:

    Config          Avg P@3   Avg P@5
    600 / 120       (lower)   (lower)
    300 / 60        1.000     0.867   <- winner

300/60 is therefore the default in app/config.py, but both are exposed here
as parameters so the evaluation scripts can still reproduce the comparison.
"""
import re
from typing import List

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

_SECTION_RE = re.compile(r"(\d+(\.\d+)*\s+[A-Z][^\n]{3,80})")


def extract_section(text: str) -> str:
    match = _SECTION_RE.search(text)
    return match.group(1).strip() if match else "Unknown section"


def chunk_documents(
    docs: List[Document],
    chunk_size: int,
    chunk_overlap: int,
) -> List[Document]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", " ", ""],
    )
    return splitter.split_documents(docs)


def assign_metadata(
    chunks: List[Document],
    document_name: str = "NICE Guideline NG59",
) -> List[Document]:
    """
    Adds chunk_id (doc-ng59-ch-XXXX), page (1-indexed), document, and a
    best-effort `section` heading extracted from the chunk text itself.
    Mutates and returns the same list, matching the notebook's behaviour.
    """
    for index, chunk in enumerate(chunks):
        base_page = chunk.metadata.get("page", 0)
        section = extract_section(chunk.page_content)

        chunk.metadata.update(
            {
                "chunk_id": f"doc-ng59-ch-{index:04d}",
                "page": base_page + 1,
                "document": document_name,
                "section": section,
            }
        )
    return chunks


def build_chunks(
    docs: List[Document],
    chunk_size: int,
    chunk_overlap: int,
) -> List[Document]:
    chunks = chunk_documents(docs, chunk_size, chunk_overlap)
    return assign_metadata(chunks)
