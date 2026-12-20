"""Server-side OpenRouter Responses API transport."""
import json
import os
from urllib.request import Request, urlopen


_runtime_api_key = ""

def set_runtime_api_key(value: str) -> None:
    global _runtime_api_key
    _runtime_api_key = value.strip()

def has_api_key() -> bool:
    return bool(os.environ.get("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") or _runtime_api_key)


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
    key = os.environ.get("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", "") or _runtime_api_key
    if not key:
        raise ValueError("OpenRouter is not configured")
    headers = {
        "Authorization": "Bearer " + key,
        "Content-Type": "application/json",
    }
    site_url = os.environ.get("OPENROUTER_SITE_URL", "")
    site_name = os.environ.get("OPENROUTER_SITE_NAME", "")
    if site_url:
        headers["HTTP-Referer"] = site_url
    if site_name:
        headers["X-OpenRouter-Title"] = site_name
    payload = {"model": model, "input": input_text}
    if instructions:
        payload["instructions"] = instructions
    req = Request("https://openrouter.ai/api/v1/responses",
                  data=json.dumps(payload).encode("utf-8"),
                  headers=headers, method="POST")
    with urlopen(req, timeout=90) as response:
        return json.loads(response.read(1000000))
