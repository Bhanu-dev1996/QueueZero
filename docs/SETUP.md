# QueueZero — local setup

This document covers **tooling and scaffolding only**. Queue logic, schema, and realtime are **not** implemented yet.

## Prerequisites

| Tool | Used for |
|------|-----------|
| **Node.js 20+** | Customer web (`apps/customer-web`) |
| **Python 3.11+** | API (`services/api`) |
| **Docker** | PostgreSQL 16 (`infra/docker-compose.yml`) |
| **Flutter 3.x** | Receptionist app (`apps/receptionist`), Android first |

## Repo layout

```text
QueueZero/
  apps/
    customer-web/     # Next.js + Tailwind (customer QR flow)
    receptionist/     # Flutter + Riverpod (reception desk)
  services/
    api/              # FastAPI + SQLAlchemy + Alembic (scaffold)
  infra/
    docker-compose.yml
    postgres/init/    # future SQL seed / migrations hook
  docs/
    QUEUEZERO_BLUEPRINT.md
```

## One-time setup

1. **Clone / open the repo** at `e:\QueueZero`.

2. **Environment file** (repo root):

   ```powershell
   Copy-Item .env.example .env
   ```

3. **PostgreSQL**:

   ```powershell
   npm run db:up
   ```

4. **API** (venv should already exist after setup; if not):

   ```powershell
   cd services\api
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

5. **Customer web** (dependencies installed by `create-next-app`):

   ```powershell
   cd apps\customer-web
   Copy-Item ..\.env.example .env.local
   # Edit NEXT_PUBLIC_API_URL if needed
   ```

6. **Flutter**:

   ```powershell
   cd apps\receptionist
   flutter pub get
   ```

## Run locally (smoke test)

From repo root, in separate terminals:

```powershell
npm run db:up
npm run dev:api
npm run dev:web
```

| Service | URL |
|---------|-----|
| API health | http://127.0.0.1:8000/health |
| OpenAPI | http://127.0.0.1:8000/docs |
| Customer web | http://localhost:3000 |
| Venue placeholder | http://localhost:3000/q/clinic-kukatpally-01 |

Receptionist app:

```powershell
cd apps\receptionist
flutter run
```

## What exists today

- FastAPI app with `/health` and CORS for `localhost:3000`
- Next.js app with home + `/q/[slug]` placeholder
- Flutter app with setup placeholder screen; **flutter_riverpod** added for later
- Postgres container ready; **no tables yet**

## Next (implementation phase)

Follow [QUEUEZERO_BLUEPRINT.md](./QUEUEZERO_BLUEPRINT.md) build order:

1. Schema + realtime API  
2. Customer join + live token (Next.js)  
3. Flutter receptionist controller  

Recommended stack decisions are documented in the blueprint and prior planning chat (FastAPI + Postgres + SSE/WS, SQL seed for demo venue).