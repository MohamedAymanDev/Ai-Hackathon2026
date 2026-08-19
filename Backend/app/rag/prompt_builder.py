"""
Grounding prompt construction (Day 3).

`GROUNDING_SYSTEM_PROMPT` is copied verbatim from the notebook, with two
fixes made on top of it:

1. In the notebook, GROUNDING_SYSTEM_PROMPT ends with a literal
   "RETRIEVED CONTEXT:\n{context}" placeholder that was never actually
   `.format()`-ted — so the model's system instructions always contained
   the raw string "{context}" instead of real context. `build_prompt` then
   appended the *real* context again lower down as "Retrieved Context:
   ...". The context was therefore duplicated (once as a dead placeholder,
   once real) instead of injected once. Here we `.format()` the context
   into the placeholder properly and don't repeat it.
2. The notebook told the model to "follow the structure in 5Pillars.json"
   — but the model has no file access, so that was a no-op instruction.
   The exact JSON shape is now spelled out explicitly in the prompt.
"""
from app.rag.retriever import RetrievalResult

GROUNDING_SYSTEM_PROMPT = """
You are a grounded medical question-answering assistant.

Your job is to answer the user's question using ONLY the information
provided in the retrieved context.

GROUNDING RULES:
1. Use only the retrieved context as evidence.
2. Do NOT use your own knowledge or information outside the context.
3. Do NOT invent, assume, or infer unsupported medical facts.
4. Every factual claim in your answer must be supported by the retrieved context.
5. If the context does not contain enough information to answer the question,
   clearly say:
   "The provided context does not contain enough information to answer this question."
6. When possible, cite the source using the document, section, and page number
   provided in the metadata.
7. Keep the answer concise, clear, and medically grounded.
8. If multiple retrieved chunks support an answer, use them together.
9. Distinguish clearly between information directly supported by the evidence
   and information that cannot be determined from the evidence.

CITATION FORMAT:
Use citations in this format:

[NG59, Section: <section>, Page: <page>]

For example:
[NG59, Section: 1.2 Assessment, Page: 8]

IMPORTANT:
- Never create a citation for information that is not present in the context.
- Never cite a page or section that was not provided in the retrieved context.
- If there is conflicting information between chunks, mention the conflict
  instead of choosing an unsupported answer.

RETRIEVED CONTEXT:
{context}
"""

# Explicit JSON shape, since the model has no access to 5Pillars.json itself.
_RESPONSE_SHAPE = """{
  "answer": "<final answer text>",
  "claims": [
    {"text": "<one factual claim>", "supported_by": ["doc-ng59-ch-0007"]}
  ],
  "citations": [
    {"chunk_id": "doc-ng59-ch-0007", "document": "NICE Guideline NG59", "section": "<section>", "page": 8}
  ],
  "grounded": true,
  "confidence": "high"
}"""


def build_context(retrieved: RetrievalResult) -> str:
    parts = []
    for chunk, score in retrieved:
        metadata = chunk.metadata
        parts.append(
            f"[Chunk ID: {metadata.get('chunk_id', 'unknown')}]\n"
            f"Document: {metadata.get('document', 'NICE Guideline NG59')}\n"
            f"Section: {metadata.get('section', 'Unknown section')}\n"
            f"Page: {metadata.get('page', 'unknown')}\n"
            f"Similarity Score: {score:.4f}\n\n"
            f"{chunk.page_content}"
        )
    return "\n\n---\n\n".join(parts)


def build_prompt(question: str, context: str) -> str:
    return f"""
{GROUNDING_SYSTEM_PROMPT.format(context=context)}

User Question:
{question}

Instructions:
- Answer using ONLY the retrieved context.
- Every factual claim must be supported by the retrieved evidence.
- Link every claim to the appropriate chunk_id.
- Use the document, section, and page from the retrieved metadata.
- Do NOT invent medical information.
- Do NOT invent citations.
- If the context is insufficient, clearly state that the evidence is insufficient.
- Return ONLY valid JSON, matching exactly this shape (no extra/missing keys):

{_RESPONSE_SHAPE}

- Do NOT use Markdown.
- Do NOT wrap the JSON in ```json or ```.
"""
