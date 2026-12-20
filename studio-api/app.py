"""Minimal iFixAi Code Error Detector web service.

The browser UI is served from ../docs. No AI, demo, or GitHub-workspace
endpoints are exposed by this service.
"""
from pathlib import Path

from fastapi import FastAPI, Response
from fastapi.staticfiles import StaticFiles

app = FastAPI(title="iFixAi Code Error Detector", docs_url=None, redoc_url=None)

@app.get("/health")
def health(response: Response):
    response.headers["Cache-Control"] = "no-store"
    return {"status": "ok", "service": "code-error-detector"}

DOCS_DIR = Path(__file__).resolve().parent.parent / "docs"
app.mount("/", StaticFiles(directory=str(DOCS_DIR), html=True), name="site")
