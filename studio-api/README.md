# iFixAi Code Error Detector service

This FastAPI service serves the standalone browser-based Code Error Detector
from the repository's `docs/` directory.

## Run locally

```bash
python -m pip install -r studio-api/requirements.txt
uvicorn app:app --app-dir studio-api --host 0.0.0.0 --port 8080
```

## Endpoints

- `GET /` — Code Error Detector web page.
- `GET /health` — health check.

The previous AI review, demo runner, and GitHub workspace API endpoints have
been removed from this service. No API keys or GitHub tokens are required.
