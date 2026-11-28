# QueueZero API (FastAPI)

Setup scaffold — no queue domain logic yet.

## Setup

```powershell
cd services/api
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

From repo root, copy `.env.example` to `.env` and start Postgres (`npm run db:up`).

## Run

```powershell
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

- Health: http://127.0.0.1:8000/health  
- OpenAPI: http://127.0.0.1:8000/docs  