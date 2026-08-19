"""
PDF loading + cleaning (Day 1 of the notebook).

We use PDFPlumberLoader, same choice made in the notebook after comparing
PyPDFLoader / PyMuPDFLoader / PDFPlumberLoader for precision on tables and
complex layouts.
"""
import re
from pathlib import Path
from typing import List

from langchain_community.document_loaders import PDFPlumberLoader
from langchain_core.documents import Document


def clean_text(text: str) -> str:
    """Same cleaning steps as the notebook's `clean_text`."""
    # 1. Collapse repeated spaces/tabs
    text = re.sub(r"[ \t]+", " ", text)
    # 2. Reduce 3+ consecutive blank lines to a single blank line
    text = re.sub(r"\n{3,}", "\n\n", text)
    # 3. Strip leading/trailing whitespace on each line
    text = "\n".join(line.strip() for line in text.splitlines())
    # 4. Collapse any remaining double spaces
    text = re.sub(r" {2,}", " ", text)
    return text.strip()


def load_and_clean_pdf(pdf_path: Path) -> List[Document]:
    """Load a PDF with PDFPlumberLoader and clean each page's text in place."""
    loader = PDFPlumberLoader(str(pdf_path))
    raw_docs = loader.load()

    for doc in raw_docs:
        doc.page_content = clean_text(doc.page_content)

    return raw_docs
