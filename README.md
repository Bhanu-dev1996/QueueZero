# QueueZero

Digital queue for clinics, labs, and salons — **QR in the browser**, **live token**, **Flutter desk app**, **WhatsApp alerts**.

| Doc | Purpose |
|-----|---------|
| [docs/QUEUEZERO_BLUEPRINT.md](docs/QUEUEZERO_BLUEPRINT.md) | Product scope & phases |
| [docs/SETUP.md](docs/SETUP.md) | Local dev (DB, API, web, Flutter) |
| [docs/PILOT.md](docs/PILOT.md) | 7-day pilot checklist |
| [docs/WHATSAPP.md](docs/WHATSAPP.md) | Meta Cloud API setup |

## v0.1 pilot — what works

| Surface | Features |
|---------|----------|
| **Customer web** | `/q/[slug]` join, live token SSE, alert channel, 2-spot banner |
| **Receptionist (Flutter)** | Live board, call next / done / no-show, reinstate, undo (5s), SSE |
| **API** | Postgres queue engine, idempotent 2-spot alerts, optional desk API key |
| **Owner** | Printable QR standee `/owner/[slug]/qr` |
| **Notifications** | WhatsApp Cloud API; MSG91 SMS fallback; leave/rejoin; desk recall |
| **Owner** | `/owner/setup` + `OWNER_API_KEY` API |

## Quick start

```powershell
Copy-Item .env.example .env
npm run db:up
npm run db:migrate
npm run db:seed
npm run dev:api
npm run dev:web
```

Flutter desk: `cd apps\receptionist` → `flutter run`

Demo venue slug: **`clinic-kukatpally-01`**

## Repo layout

```text
apps/customer-web   # Next.js
apps/receptionist   # Flutter
services/api        # FastAPI + Alembic
infra/              # Docker Postgres (port 15432)
docs/
```