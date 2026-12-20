"""Server-side OpenRouter Responses API transport."""
import json
import os
from urllib.request import Request, urlopen



def create_response(model: str, input_text: str, instructions: str = "") -> dict:
    key = os.environ.get("OPENROUTER_API_KEY", "")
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
