"""
Validate a generated answer against schema/5Pillars.json (Day 3).

Known conflict, resolved here: 5Pillars.json requires `claims` and
`citations` to each have minItems: 1. But the refusal answers we build
ourselves in refusal.py intentionally return `claims: []` and
`citations: []` (there's no evidence to cite when we're refusing).
Validating a refusal answer against this schema would always fail.

Resolution: refusal answers are built directly by our own code (not by the
model), so there's nothing to "trust but verify" there — schema validation
is skipped for them by design. Only model-generated answers are validated.
See refusal.py and pipeline.py for where this distinction is enforced.
"""
import json
from functools import lru_cache
from pathlib import Path
from typing import Tuple

from jsonschema import ValidationError, validate

from app.config import get_settings


@lru_cache
def _load_schema() -> dict:
    settings = get_settings()
    schema_path: Path = settings.resolve(settings.schema_path)
    with open(schema_path, encoding="utf-8") as f:
        return json.load(f)


def validate_answer(answer: dict) -> Tuple[bool, str | None]:
    """Returns (is_valid, error_message_or_None)."""
    try:
        validate(instance=answer, schema=_load_schema())
        return True, None
    except ValidationError as e:
        return False, e.message
