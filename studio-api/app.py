"""Fixed, mock-only iFixAi demo API. No arbitrary commands or credentials."""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from threading import Lock

app = FastAPI(title="iFixAi Studio API")
app.add_middleware(CORSMiddleware, allow_origins=["https://pabasara-malinda209.github.io"], allow_methods=["GET","POST"], allow_headers=["Content-Type"])
lock = Lock()

@app.get("/health")
def health():
    return {"status": "ok", "mode": "mock"}

def command(args, cwd):
    result = subprocess.run([sys.executable, "-m", "ifixai.cli.main", *args], cwd=cwd, capture_output=True, text=True, timeout=180)
    return result

@app.post("/demo")
def demo():
    if not lock.acquire(blocking=False):
        raise HTTPException(429, "A demo is already running")
    try:
        with tempfile.TemporaryDirectory() as tmp:
            for args in [["author","reference","-o","reference.yaml"],["validate","reference.yaml"]]:
                r = command(args,tmp)
                if r.returncode != 0:
                    raise HTTPException(500,"Engine setup failed; check server logs")
            r = command(["run","--provider","mock","--eval-mode","self","--fixture","reference.yaml","--output","results","--artifact-out","results/scorecard.html"],tmp)
            if r.returncode not in (0,2):
                raise HTTPException(500,"Engine run failed; check server logs")
            report = Path(tmp)/"results"/"scorecard.html"
            if not report.is_file():
                raise HTTPException(500,"Engine did not produce a scorecard")
            return {"mode":"mock","exit_code":r.returncode,"output":r.stdout[-20000:],"scorecard_html":report.read_text(encoding="utf-8")}
    except subprocess.TimeoutExpired:
        raise HTTPException(504,"Engine timed out")
    finally:
        lock.release()

# Serve the actual Studio UI at the Wasmer app root. Keep API routes above this mount.
DOCS_DIR = Path(__file__).resolve().parent.parent / "docs"
app.mount("/", StaticFiles(directory=str(DOCS_DIR), html=True), name="studio")
