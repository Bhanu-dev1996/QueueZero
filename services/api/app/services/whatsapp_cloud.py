import logging
import re

import httpx

from app.config import settings

logger = logging.getLogger("queuezero.whatsapp")

_PHONE_DIGITS = re.compile(r"\d+")


def normalize_whatsapp_to(phone: str) -> str:
    """E.164 digits without '+' for Graph API `to` field (default country 91)."""
    digits = "".join(_PHONE_DIGITS.findall(phone))
    if not digits:
        raise ValueError("empty phone")

    cc = settings.whatsapp_default_country_code.strip("+")
    if len(digits) == 10 and cc:
        return f"{cc}{digits}"
    if digits.startswith(cc) or len(digits) > 10:
        return digits
    return f"{cc}{digits}" if cc else digits


async def send_whatsapp_text(to_phone: str, body: str) -> bool:
    if not settings.whatsapp_enabled:
        return False

    token = settings.whatsapp_access_token.strip()
    phone_id = settings.whatsapp_phone_number_id.strip()
    if not token or not phone_id:
        logger.error("WHATSAPP_ENABLED but missing ACCESS_TOKEN or PHONE_NUMBER_ID")
        return False

    try:
        to = normalize_whatsapp_to(to_phone)
    except ValueError:
        logger.error("Invalid WhatsApp recipient: %s", to_phone)
        return False

    url = (
        f"https://graph.facebook.com/{settings.whatsapp_api_version}"
        f"/{phone_id}/messages"
    )
    payload = {
        "messaging_product": "whatsapp",
        "recipient_type": "individual",
        "to": to,
        "type": "text",
        "text": {"preview_url": True, "body": body[:4096]},
    }

    if settings.whatsapp_use_template and settings.whatsapp_template_name:
        payload = _template_payload(to, body)

    try:
        async with httpx.AsyncClient(timeout=20.0) as client:
            response = await client.post(
                url,
                headers={
                    "Authorization": f"Bearer {token}",
                    "Content-Type": "application/json",
                },
                json=payload,
            )
    except httpx.HTTPError as exc:
        logger.exception("WhatsApp HTTP error: %s", exc)
        return False

    if response.is_success:
        logger.info("WhatsApp sent to %s", to)
        return True

    logger.error(
        "WhatsApp send failed status=%s body=%s",
        response.status_code,
        response.text[:500],
    )
    return False


def _template_payload(to: str, body: str) -> dict:
    """Optional UTILITY template (single {{1}} body var) when business-initiated messages require templates."""
    return {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "template",
        "template": {
            "name": settings.whatsapp_template_name,
            "language": {"code": settings.whatsapp_template_language},
            "components": [
                {
                    "type": "body",
                    "parameters": [{"type": "text", "text": body[:1024]}],
                }
            ],
        },
    }