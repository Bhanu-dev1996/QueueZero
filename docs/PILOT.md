# QueueZero — 7-day pilot checklist

Use this with one clinic/lab/salon before paid rollout (O-08).

## Before day 1

- [ ] Merge/release on `main`; deploy or run stable stack on a PC at the venue (or VPS).
- [ ] Postgres migrated + demo venue configured (or real venue slug/name in seed).
- [ ] `CUSTOMER_WEB_BASE_URL` / `NEXT_PUBLIC_SITE_URL` = URL phones can open (HTTPS in production).
- [ ] Print QR standee: `/owner/<slug>/qr` → **Print A5**.
- [ ] WhatsApp: Meta test numbers or approved template — [WHATSAPP.md](./WHATSAPP.md).
- [ ] Desk: Flutter app on Android tablet/phone; optional `RECEPTION_API_KEY`.

## Daily flow (reception)

1. Open **QueueZero Desk** (Flutter).
2. Customer scans QR → joins on web (name + phone + alert channel).
3. **Call next** → **Done** or **No-show** (undo within 5s if needed).
4. Customers get live token + ~2-spot alert (WhatsApp / browser).

## What to measure (O-06 preview)

| Metric | How |
|--------|-----|
| Tokens issued | `SELECT COUNT(*) FROM tokens WHERE venue_id = ...` per day |
| Tokens served | `status = 'done'` |
| No-shows | `held` / manual count |
| Lobby feel | Daily owner feedback (5 min) |

## Pilot URLs (local dev)

| Role | URL |
|------|-----|
| Customer join | http://localhost:3000/q/clinic-kukatpally-01 |
| Owner QR | http://localhost:3000/owner/clinic-kukatpally-01/qr |
| API docs | http://127.0.0.1:8000/docs |

## End of pilot

- [ ] Owner interview: less crowding? staff stress?
- [ ] Decision: ₹799/mo continue, adjust ETA, or multi-counter (post-pilot).
- [ ] Backlog: Razorpay (Phase 3), `daily_metrics` job, owner dashboard.

## Support contacts

Document venue reception mobile and your support WhatsApp for the pilot week.