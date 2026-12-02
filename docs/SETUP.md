# QueueZero — local setup

Local dev setup for the monorepo. For go-live at one venue, use **[PILOT.md](./PILOT.md)**.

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

## Database migrate + seed

Postgres is published on **host port 15432** (avoids local Postgres on 5432/5433).

```powershell
npm run db:up
npm run db:migrate
npm run db:seed
```

Demo venue slug: `clinic-kukatpally-01`

Try API: http://127.0.0.1:8000/docs — join via `POST /venues/clinic-kukatpally-01/join`

### Desk polish (undo + optional auth)

- After **Call next / Done / No-show / Reinstate**, Flutter shows a **5s Undo** snackbar (R-06).
- Set `RECEPTION_API_KEY` in `.env` to lock desk routes; pass the same value to Flutter:
  `flutter run --dart-define=RECEPTION_API_KEY=your-secret`
- Leave `RECEPTION_API_KEY` empty for local dev (no header required).

### Owner QR kit (O-05)

- Printable A5: http://localhost:3000/owner/clinic-kukatpally-01/qr
- Set `NEXT_PUBLIC_SITE_URL` in `apps/customer-web/.env.local` to the URL **customer phones** use before printing (not `localhost` on a standee).

### WhatsApp alerts

See **[WHATSAPP.md](./WHATSAPP.md)** for Meta Cloud API tokens, templates, and testing.

### Phase 2 (owner, hours, leave, recall)

- **Owner API:** set `OWNER_API_KEY` in `.env`, then `POST /owner/venues` or use **http://localhost:3000/owner/setup**
- **Hours:** venues have `opens_at` / `closes_at` (seed demo: 09:00–18:00 Asia/Kolkata); toggle `is_open` via `PATCH /owner/venues/{slug}`
- **Customer leave/rejoin:** buttons on the live token screen
- **Desk recall:** **Recall / ring current** when someone is being served
- **SMS fallback:** `SMS_ENABLED=true` + `MSG91_AUTH_KEY` when WhatsApp fails

Run migration after pull: `npm run db:migrate`

## What exists today

- FastAPI queue API + SSE streams (Step 1 backend)
- Next.js customer join + live token at `/q/[slug]` (Step 2)
- Flutter receptionist board + controls (Step 3)
- Phase 2 alerts, desk undo/auth, owner QR, WhatsApp Cloud API — see [README](../README.md)