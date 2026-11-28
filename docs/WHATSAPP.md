# WhatsApp Cloud API (QueueZero)

QueueZero sends **join confirmation** and **2-spots-away** alerts via [Meta WhatsApp Cloud API](https://developers.facebook.com/docs/whatsapp/cloud-api).

## 1. Meta setup (one-time)

1. Create a [Meta Developer](https://developers.facebook.com/) app → add **WhatsApp** product.
2. In **WhatsApp → API Setup**, copy:
   - **Phone number ID**
   - **Temporary access token** (or create a System User token for production)
3. Add **recipient test numbers** under API Setup until your business is verified (dev mode).
4. For **production** outbound messages to customers who only joined via web, Meta usually requires an approved **utility template**. Create one in WhatsApp Manager and set template env vars below.

### Suggested template (submit in Meta)

**Name:** `queuezero_alert` · **Category:** Utility · **Language:** English

**Body:**

```text
{{1}}
```

**Sample {{1}}:**

```text
Demo Clinic: T-14 — you're about 2 spots away. Please head over. https://your-domain.com/q/clinic-kukatpally-01?token=...
```

Use the same template for confirmation by passing the join message as `{{1}}`, or create a second template `queuezero_confirm` and extend the API later.

## 2. Environment variables

Add to repo root `.env` (never commit real tokens):

```env
WHATSAPP_ENABLED=true
WHATSAPP_ACCESS_TOKEN=your_meta_token
WHATSAPP_PHONE_NUMBER_ID=your_phone_number_id
WHATSAPP_DEFAULT_COUNTRY_CODE=91

# Links inside messages (must be reachable by customer phones)
CUSTOMER_WEB_BASE_URL=https://your-domain.com
```

**Optional — template mode** (recommended for production business-initiated messages):

```env
WHATSAPP_USE_TEMPLATE=true
WHATSAPP_TEMPLATE_NAME=queuezero_alert
WHATSAPP_TEMPLATE_LANGUAGE=en
```

Template should expose one body variable `{{1}}` containing the full message text, or adjust `whatsapp_cloud.py` to match your template structure.

## 3. Install & restart API

```powershell
cd services\api
.\.venv\Scripts\pip install -r requirements.txt
# Restart npm run dev:api
```

## 4. Test

1. Customer joins with **WhatsApp** channel selected on `/q/<slug>`.
2. Check API logs for `WhatsApp sent to ...` or error body from Graph API.
3. Move queue with receptionist **Call next** until customer is ≤2 spots away — one **two_spot_alert** per token.

## 5. SMS fallback (S-05)

If WhatsApp send fails and channel is `whatsapp`, the API attempts SMS only when `SMS_ENABLED=true` (provider not wired yet — Twilio/MSG91 next).

## Troubleshooting

| Symptom | Likely cause |
|--------|----------------|
| `401` from Graph | Expired or wrong `WHATSAPP_ACCESS_TOKEN` |
| `131026` / template errors | Need approved template + `WHATSAPP_USE_TEMPLATE=true` |
| Message not received | Recipient not in test list (dev mode) |
| Wrong number | Set `WHATSAPP_DEFAULT_COUNTRY_CODE` (default `91`) |