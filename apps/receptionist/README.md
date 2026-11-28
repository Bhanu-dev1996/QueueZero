# QueueZero — receptionist (Flutter)

Android-first desk controller for Phase 1.

## Prerequisites

- API running: `npm run dev:api` on the host
- Demo venue seeded: `npm run db:seed`
- Same Wi‑Fi for a **physical phone** (use your PC’s LAN IP, not `127.0.0.1`)

## Run

```powershell
cd apps\receptionist
flutter pub get
flutter run
```

### API URL

| Target | Default base URL |
|--------|------------------|
| Android emulator | `http://10.0.2.2:8000` |
| Windows / desktop | `http://127.0.0.1:8000` |
| Physical device | `flutter run --dart-define=API_BASE_URL=http://<YOUR_LAN_IP>:8000` |

## Features (Step 3)

- Live board (now serving, next up, waiting, on hold)
- **Call next**, **Done**, **No-show**, **Reinstate**
- SSE refresh from `/venues/{slug}/stream`
- Haptics on call next

Default venue slug: `clinic-kukatpally-01` (`lib/config.dart`).