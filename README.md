# QueueZero

Digital queue for clinics, labs, and salons — QR join in the browser, live token view, Flutter receptionist controller.

| Doc | Purpose |
|-----|---------|
| [docs/QUEUEZERO_BLUEPRINT.md](docs/QUEUEZERO_BLUEPRINT.md) | Product scope, user stories, phases |
| [docs/SETUP.md](docs/SETUP.md) | Local dev setup (monorepo) |

## Monorepo (setup complete)

| Path | Stack | Status |
|------|--------|--------|
| `apps/customer-web` | Next.js 15 + Tailwind | Scaffold + `/q/[slug]` placeholder |
| `apps/receptionist` | Flutter + Riverpod | Scaffold placeholder screen |
| `services/api` | FastAPI | `/health` only |
| `infra/` | Docker Compose | PostgreSQL 16 (no schema yet) |

Quick start: see [docs/SETUP.md](docs/SETUP.md).

```powershell
Copy-Item .env.example .env
npm run db:up
npm run dev:api
npm run dev:web
```