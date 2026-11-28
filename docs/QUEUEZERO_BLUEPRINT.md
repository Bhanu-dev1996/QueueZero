# QueueZero — Product & Engineering Blueprint

> Derived from `queuezero_flutter_plan.ods` (Flutter receptionist + Next.js customer web).  
> **Status:** Planning doc. **Repo setup** is done — see [SETUP.md](./SETUP.md). Implementation not started.

## Vision

QueueZero replaces paper tokens at **clinics, labs, and salons** with a **QR → browser join** flow (no app install), a **live token screen** for customers, and a **receptionist controller** that keeps the queue moving. Headline value: customers get a **“2 spots away”** alert so they can wait outside the lobby instead of crowding reception.

Example customer URL: `queuezero.app/q/<venue-slug>` (e.g. `clinic-kukatpally-01`).

---

## Architecture snapshot

```mermaid
flowchart LR
  subgraph customer
    QR[Reception QR]
    Web[Next.js + Tailwind]
    QR --> Web
  end
  subgraph staff
    Flutter[Receptionist Flutter app]
  end
  subgraph platform
    API[Backend + PostgreSQL]
    RT[WebSockets / SSE / Supabase Realtime]
    API --> RT
  end
  subgraph owner
    Owner[Owner view]
  end
  Web <-->|join, live token| API
  Flutter <-->|queue controls| API
  Owner <-->|setup, insights| API
  RT --> Web
  RT --> Flutter
```

| Surface | Technology | Notes |
|--------|------------|--------|
| Customer join + live token | **Next.js + Tailwind** | Not Flutter Web — fast first load on 4G |
| Receptionist controller | **Flutter (Dart), Android first** | Tablet-friendly layout; Riverpod |
| Backend | **PostgreSQL** + **FastAPI** *or* **Supabase** | **Open decision** |
| Realtime | WebSockets / SSE / Supabase channels | Broadcast on every queue change |
| Notifications (Phase 2) | WhatsApp Cloud API + SMS fallback | `alert_sent` idempotency on tokens |
| Billing (Phase 3) | Razorpay Subscriptions, UPI AutoPay | Plans enforced via `plan_status` on venue |

---

## Revised Phase 1 build order

Build in this sequence (not “all Phase 1 stories at once”):

| Order | Step | Why |
|------:|------|-----|
| 1 | **Schema and realtime backend** | Receptionist app needs real queue state to test |
| 2 | **Next.js customer screen** | Zero-install join + live token view |
| 3 | **Flutter receptionist controller** | Built last against working API + customer flow |

---

## Roadmap phases

| Phase | Theme | Story count (approx.) |
|-------|--------|------------------------|
| **Phase 1** | Core loop: join, live token, reception board, queue engine, tenant scoping | 18 |
| **Phase 2** | Alerts, confirmation, leave/rejoin, QR kit, operating hours, recall/tablet polish | 12 |
| **Phase 3** | Pilot (3–5 venues), daily metrics, reports, Razorpay billing | 5 |
| **Post-pilot** | Multi-counter, smart ETA, pause, priority walk-in, counter switcher | 6 |

**Phase 1 v1 scope (explicitly small):** live board, **Call Next**, **Hold / No-Show**, **Complete (Done)**, **undo toast** only. Defer multi-counter and priority override until after pilot.

---

## Technology choices (Updated Stack)

| Piece | Choice | Notes |
|-------|--------|--------|
| Customer live token view | Next.js + Tailwind | Avoid heavy initial bundle on mobile 4G |
| Receptionist controller | Flutter (Dart) | Android first; responsive for tablet |
| State management | Riverpod | Stream providers for live board |
| Realtime (Flutter) | `supabase_flutter` **or** `web_socket_channel` / SSE (FastAPI) | Depends on backend choice |
| Haptics and sound | `HapticFeedback` + `audioplayers` | Recall / ring cue |
| Undo toast | `SnackBar` with action | 5-second duration |
| Receptionist push | Firebase Cloud Messaging | Optional — e.g. booked patient arrived |
| API contract | **Dart client from OpenAPI** | No shared TS types with Next.js |

---

## Trade-offs

| Topic | What to know |
|-------|----------------|
| **Two languages** | Stack is mostly TypeScript; Flutter adds Dart. Budget extra Phase 1 time or the receptionist app becomes the bottleneck (14-day plan). |
| **No shared code** | Unlike Expo, Flutter cannot share validation/types with Next.js — OpenAPI-generated client is critical. |
| **Keep v1 small** | Board + Call Next + Hold/No-Show + Complete + undo only. |
| **Android first** | Target Hyderabad clinics/salons on Android; defer iOS until a paying client asks. |

---

## Queue engine (system)

- **Token codes:** Sequential per counter, displayed as e.g. `T-14`.
- **Lifecycle:** `waiting` → `alerted` → `serving` → `held` → `done` | `no_show` (with `created_at` / `served_at`).
- **ETA (Phase 1):** `people_ahead × venue average_service_minutes` (owner-configured, story O-02).
- **ETA (post-pilot):** Blend with rolling average of recent `served_at - created_at` (C-07).
- **Realtime (S-03):** Every join, Call Next, No-Show, Done, etc. updates PostgreSQL and **broadcasts**; clients refresh position and ETA in **&lt; 1s** (C-05).
- **Tenancy (S-01):** All data scoped by `venue_id` (row-level scoping in PostgreSQL).

---

## Customer design rule (C-08)

Token screen shows only:

1. Your Token  
2. Now Serving  
3. Estimated Wait  
4. Alert status (2-spots-away)

No ads, no extra forms on the token view.

---

## Business & pilot (Phase 3)

| Item | Detail |
|------|--------|
| Pilot | 3–5 local venues, **7-day free trial**, daily feedback |
| Pricing | **₹799/mo** — single queue |
| | **₹1,499/mo** — multi-doctor/chair, daily reports, WhatsApp alerts |
| Payments | Razorpay Subscriptions + UPI AutoPay; `plan_status` on venue |

---

## Open decisions (decide before build)

1. **Backend:** FastAPI (custom) vs Supabase (auth, realtime, Postgres bundled).
2. **Owner Phase 1:** O-01 (venue profile + slug) is tagged Phase 2 in the sheet, but join flow needs a venue — likely **minimal seed/admin** in Phase 1.
3. **Rejoin / reinstate rules (C-14, R-05):** Where reinstated tokens re-enter the queue.
4. **Daily reports (O-07):** Delivery channel — email, WhatsApp, or in-app only.
5. **FCM for reception:** Required in Phase 1 or optional later?

---

## User stories

Columns: **ID · Role · Epic · User story · Acceptance criteria · Phase · Platform**

### Customer (C-01 – C-14)

| ID | Epic | Phase | Platform | User story (summary) | Acceptance criteria |
|----|------|-------|----------|----------------------|---------------------|
| C-01 | Join queue | Phase 1 | Customer web (Next.js) | Scan QR, join without installing an app | QR opens `queuezero.app/q/<slug>`; no login; fast on 4G |
| C-02 | Join queue | Phase 1 | Customer web (Next.js) | Enter name and phone/WhatsApp | Required fields; valid phone; token issued `waiting` |
| C-03 | Join queue | Post-pilot | Customer web (Next.js) | Pick doctor/chair when multiple counters | Selector only if multi-counter; token under chosen counter |
| C-04 | Live token | Phase 1 | Customer web (Next.js) | See token, now serving, people ahead | All three on one screen; ahead from serving token |
| C-05 | Live token | Phase 1 | Customer web (Next.js) | Live updates without refresh | Updates &lt; 1s after receptionist action |
| C-06 | Live token | Phase 1 | Customer web (Next.js) | Estimated wait time | ETA = ahead × average service minutes |
| C-07 | Live token | Post-pilot | Customer web (Next.js) | ETA adjusts to actual pace | Blend formula with rolling served durations |
| C-08 | Live token | Phase 1 | Customer web (Next.js) | Calm 4-element screen only | No ads/forms; four elements only |
| C-09 | Live token | Phase 1 | Customer web (Next.js) | See Held / No-Show status | Clear status when receptionist changes token |
| C-10 | Notifications | Phase 2 | Customer web (Next.js) | Choose WhatsApp / SMS / browser alert | Toggle saved on token |
| C-11 | Notifications | Phase 2 | Customer web (Next.js) | Confirmation after join | Message with token + link |
| C-12 | Notifications | Phase 2 | Customer web (Next.js) | Alert when ≤ 2 spots away | Fire once when `user_token - serving <= 2` |
| C-13 | Leave / rejoin | Phase 2 | Customer web (Next.js) | Leave / release spot | Spot freed; others’ positions/ETAs recalc |
| C-14 | Leave / rejoin | Phase 2 | Customer web (Next.js) | Delay or rejoin | Valid token; rejoin rule TBD |

### Receptionist (R-01 – R-12)

| ID | Epic | Phase | Platform | User story (summary) | Acceptance criteria |
|----|------|-------|----------|----------------------|---------------------|
| R-01 | Queue board | Phase 1 | Receptionist app (Flutter) | Live board: Now Serving, Next Up, Waiting, Hold/No-Show | Four sections live; Next Up = 2-spot zone |
| R-02 | Queue controls | Phase 1 | Receptionist app (Flutter) | One-tap Call Next | Advances serving; broadcast; 2-spot alert eligible |
| R-03 | Queue controls | Phase 1 | Receptionist app (Flutter) | Mark current token Done | Done ≠ No-Show; `served_at` recorded |
| R-04 | Queue controls | Phase 1 | Receptionist app (Flutter) | Skip / No-Show unarrived | Token to Held bucket; line keeps moving |
| R-05 | Queue controls | Phase 1 | Receptionist app (Flutter) | Reinstate held / no-show | Restore from Held list; re-entry rule TBD |
| R-06 | Error-proofing | Phase 1 | Receptionist app (Flutter) | Undo toast 5s after action | Undo restores prior state |
| R-07 | Error-proofing | Phase 1 | Receptionist app (Flutter) | High contrast, large targets, haptics | Call Next primary; haptics; contrast |
| R-08 | Queue controls | Phase 2 | Receptionist app (Flutter) | Recall / Ring current call | Re-alert without advancing queue |
| R-09 | Queue controls | Phase 2 | Receptionist app (Flutter) | Tablet layout at desk | Same controls, wider layout |
| R-10 | Queue controls | Post-pilot | Receptionist app (Flutter) | Pause queue | Call Next disabled; customers see paused |
| R-11 | Queue controls | Post-pilot | Receptionist app (Flutter) | Priority / walk-in override | Insert ahead; others shift |
| R-12 | Multi-counter | Post-pilot | Receptionist app (Flutter) | Switch counters | Board for selected counter |

### Owner (O-01 – O-09)

| ID | Epic | Phase | Platform | User story (summary) | Acceptance criteria |
|----|------|-------|----------|----------------------|---------------------|
| O-01 | Setup | Phase 2 | Owner view | Create venue profile + category | Name, slug, category; slug → QR URL |
| O-02 | Setup | Phase 1 | Owner view | Set average service time | Minutes saved; used in ETA |
| O-03 | Setup | Phase 2 | Owner view | Operating hours / open-closed | Block join when closed; message shown |
| O-04 | Setup | Post-pilot | Owner view | Configure counters | Add/name/activate counters |
| O-05 | QR kit | Phase 2 | Owner view | Download printable A5 QR standee | QR + 3-step instructions |
| O-06 | Insights | Phase 3 | Owner view | Daily summary dashboard | Served, avg wait, no-shows, peak hours from `daily_metrics` |
| O-07 | Insights | Phase 3 | Owner view | Daily reports (₹1,499 plan) | Channel TBD |
| O-08 | Pilot & billing | Phase 3 | Owner view | 7-day free trial | 3–5 pilots; feedback |
| O-09 | Pilot & billing | Phase 3 | Owner view | Razorpay monthly subscription | UPI AutoPay; `plan_status` on venue |

### System (S-01 – S-06)

| ID | Epic | Phase | Platform | User story (summary) | Acceptance criteria |
|----|------|-------|----------|----------------------|---------------------|
| S-01 | Data | Phase 1 | Backend | `venue_id` scoping everywhere | RLS / scoped queries |
| S-02 | Queue engine | Phase 1 | Backend | Sequential tokens + lifecycle | Status + timestamps |
| S-03 | Queue engine | Phase 1 | Backend | Broadcast on every change | Clients refresh position/ETA |
| S-04 | Notifications | Phase 2 | Backend | `alert_sent` idempotency | One 2-spot alert per token |
| S-05 | Notifications | Phase 2 | Backend | SMS fallback if WhatsApp fails | Fallback for alert + confirmation |
| S-06 | Insights | Phase 3 | Backend | `daily_metrics` rollup job | One row per venue per day |

---

## Footnote (from source sheet)

Phase names follow the blueprint roadmap: **Phase 1** = core loop, **Phase 2** = alerts and QR kit, **Phase 3** = pilot and billing. **Post-pilot** = multi-counter, priority override, pause, and related items.

---

## Source

- Spreadsheet: `queuezero_flutter_plan.ods` (User Stories, Updated Stack, Trade-offs, Revised Phase 1).
- Repo: [QueueZero](../README.md)