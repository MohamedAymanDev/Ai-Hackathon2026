"""
Gemini call + JSON parsing (Day 3).

Fixes applied on top of the notebook:
- Cell 47 hard-coded the real API key as a plaintext string assigned to
  os.environ["GEMINI_API_KEY"]. That key must be revoked in Google AI
  Studio — anyone who has seen the notebook file can use it. This module
  never contains a key; it's read from Settings (.env) at call time.
- Cell 110 had `genai.Client(api_key=os.getenv("AQ.Ab8R...<the key itself>"))`
  — i.e. it passed the *key value* as the *environment variable name* to
  os.getenv(), which would return None and silently fall back to
  unauthenticated/default client behaviour. Fixed to read the correct env
  var name via Settings.
"""
import json

from google import genai

from app.config import get_settings


class GenerationError(RuntimeError):
    """Raised when Gemini's response cannot be parsed as JSON."""


def _get_client() -> genai.Client:
    settings = get_settings()
    if not settings.gemini_api_key:
        raise RuntimeError(
            "GEMINI_API_KEY is not set. Copy .env.example to .env and fill it in."
        )
    return genai.Client(api_key=settings.gemini_api_key)


def generate_answer(prompt: str) -> dict:
    """Call Gemini and parse its response as JSON (the 5Pillars shape)."""
    settings = get_settings()
    client = _get_client()

    response = client.models.generate_content(
        model=settings.gemini_model,
        contents=prompt,
    )

    text = (response.text or "").strip()
    # Defensive: strip accidental ```json fences even though the prompt forbids them.
    if text.startswith("```"):
        text = text.strip("`")
        if text.lower().startswith("json"):
            text = text[4:].strip()

    try:
        return json.loads(text)
    except json.JSONDecodeError as e:
        raise GenerationError(f"Gemini did not return valid JSON: {e}\nRaw: {text[:500]}") from e
