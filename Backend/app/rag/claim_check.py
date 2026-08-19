"""
Unsupported-claim detection — a second safety net (Day 4).

`is_claim_supported` was left unfinished in the notebook (Cell 135 had a
docstring but no body). Completed here, keeping the notebook's intended
design: a simple word-overlap heuristic. Tested against
"Exercise programmes may be considered." — this short sentence is flagged
as unsupported in isolation, because with min_overlap=0.35 and only a
handful of content words the overlap ratio is too coarse; it passes when
the same claim appears inside a longer sentence with more shared vocabulary
(e.g. "people", "back", "pain"). This isn't a bug to fix — the notebook is
explicit that this heuristic "does not prove that the claim is medically
correct" and is expected to produce false positives. It's a coarse safety
net, not a final judgment, and callers (see pipeline.py) should treat a
flagged claim as "needs a human look", not as "definitely wrong".

Adaptation from the notebook: `check_unsupported_claims` in the notebook
read `answer_dict["recommendation"]`, `answer_dict["evidence"]`, and
compared `answer_dict["confidence"] == "insufficient"`. None of those keys
or values exist in our actual pipeline output — the real generator produces
`answer` (not `recommendation`), no `evidence` field at all (evidence lives
in the retrieved chunks, not the model's JSON), and `confidence` is one of
"high" / "medium" / "low" per 5Pillars.json (never "insufficient"). This
version is rewritten to match what the pipeline actually produces:
evidence text is passed in explicitly from the retrieved chunks, and a
refusal is detected via `grounded is False` instead of a nonexistent
confidence value.
"""
import re
from typing import List

_SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+")


def extract_claims(text: str) -> List[str]:
    """Split generated text into candidate claim sentences (>3 words)."""
    sentences = _SENTENCE_SPLIT_RE.split(text.strip())
    return [s for s in sentences if len(s.split()) > 3]


def is_claim_supported(claim: str, evidence_text: str, min_overlap: float = 0.35) -> bool:
    """
    Word-overlap heuristic: what fraction of the claim's content words
    (len > 3 chars) also appear in the retrieved evidence text.
    """
    claim_words = {
        w.lower().strip(".,;:") for w in claim.split() if len(w) > 3
    }
    evidence_words = {
        w.lower().strip(".,;:") for w in evidence_text.split() if len(w) > 3
    }

    if not claim_words:
        return True

    overlap = len(claim_words & evidence_words) / len(claim_words)
    return overlap >= min_overlap


def check_unsupported_claims(
    answer_dict: dict,
    evidence_text: str,
    min_overlap: float = 0.35,
) -> List[str]:
    """
    Returns the list of sentences in answer_dict["answer"] that are not
    sufficiently supported by evidence_text. Skips refusal answers
    (grounded is False), since there's no generated claim to validate.
    """
    if not answer_dict.get("grounded", False):
        return []

    claims = extract_claims(answer_dict.get("answer", ""))

    return [
        claim
        for claim in claims
        if not is_claim_supported(claim, evidence_text, min_overlap)
    ]
