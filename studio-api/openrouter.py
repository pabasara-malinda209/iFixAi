"""Server-side OpenRouter Responses API client."""
import json
import os
from openrouter_responses import create_response

def review_code(instruction: str, code: str, model: str | None = None) -> str:
    key = os.environ.get("OPENROUTER_API_KEY", "")
    if not key:
        raise ValueError("OpenRouter is not configured")
    result = create_response(model or os.environ.get("OPENROUTER_MODEL", "openai/gpt-4o-mini"), code, instruction)
    # Responses API returns text in output message content blocks.
    answer = result.get("output_text")
    if not isinstance(answer, str):
        answer = "\n".join(
            part["text"]
            for item in result.get("output", [])
            if isinstance(item, dict) and item.get("type") == "message"
            for part in item.get("content", [])
            if isinstance(part, dict) and part.get("type") == "output_text"
            and isinstance(part.get("text"), str)
        )
    if not answer.strip():
        raise ValueError("Provider returned no text")
    if not isinstance(answer, str):
        raise ValueError("Invalid provider response")
    return answer
