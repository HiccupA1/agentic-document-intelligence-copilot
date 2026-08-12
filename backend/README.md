# PO Agent Backend

FastAPI service for the mock Product Owner Agent.

## Run Locally

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

## Endpoints

- `GET /health`
- `POST /agent/run`
- `GET /tools`
- `POST /tools/run`
- `GET /llm/status`
- `GET /metrics`
- `POST /benchmark`

## Optional GitHub Integration

Set `GITHUB_REPO_OWNER` and `GITHUB_REPO_NAME` to search/read public issues. Add `GITHUB_TOKEN` only when you need private repo access, higher rate limits, or issue creation.

## Evaluation

```powershell
python -m evaluation.runner
```
