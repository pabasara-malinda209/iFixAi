# Studio demo API
This is a mock-only integration, not a live agent or AI auto-fix service. GitHub Pages cannot run Python. Deploy this directory to a Python web service separately (Python 3.12).
Install: `pip install -r requirements.txt`
Start: `uvicorn app:app --host 0.0.0.0 --port 8000` (use the platform PORT variable if required).
Endpoints: GET /health, POST /demo. The demo uses fixed inputs and no API keys. It runs the installed PyPI ifixai package, not necessarily the current repository revision; install the repository instead for matching revisions. Public deployment requires authentication, rate limiting and resource limits before production. CORS is not authentication. No service is provisioned by this commit.
