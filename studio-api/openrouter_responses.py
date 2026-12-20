"""Server-side OpenRouter Responses API transport."""
import os
import requests


_runtime_api_key = ""


def set_runtime_api_key(value: str) -> None:
    global _runtime_api_key
    _runtime_api_key = value.strip()


def has_api_key() -> bool:
    return bool(os.environ.get("OPENROUTER_API_KEY", "").strip() or _runtime_api_key)


MODEL_IDS = (
    "prime-intellect/intellect-4:free",
    "langchain/raven-1:free",
    "nvidia/nemotron-3.5-decision-8b:free",
    "scaledown/toolcall-fast:free",
    "~recursive/flint-latest:free",
    "google/gemma-4-31b-it:free",
    "google/gemma-4-26b-a4b-it:free",
    "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free",
    "nvidia/nemotron-3-ultra-550b-a55b:free",
    "fish-audio/s2.1-pro-free:free",
    "nvidia/nemotron-3.5-lightning:free",
    "z-ai/glm-5.3:free",
    "nvidia/nemotron-3.5-super-vl:free",
)


def create_response(model: str, input_text: str, instructions: str = "") -> dict:
    # Keep the API key server-side. Never put a real key in this source file.
    api_key = os.environ.get("OPENROUTER_API_KEY", "").strip() or _runtime_api_key
    if not api_key:
        raise ValueError("OpenRouter is not configured")

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    site_url = os.environ.get("OPENROUTER_SITE_URL", "").strip()
    site_name = os.environ.get("OPENROUTER_SITE_NAME", "").strip()
    if site_url:
        headers["HTTP-Referer"] = site_url
    if site_name:
        headers["X-OpenRouter-Title"] = site_name

    payload = {"model": model, "input": input_text}
    if instructions:
        payload["instructions"] = instructions

    response = requests.post(
        url="https://openrouter.ai/api/v1/responses",
        headers=headers,
        json=payload,
        timeout=90,
    )
    response.raise_for_status()
    return response.json()
