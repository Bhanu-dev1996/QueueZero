import logging
import urllib.parse

import httpx

from app.config import settings
from app.services.whatsapp_cloud import normalize_whatsapp_to

logger = logging.getLogger("queuezero.sms")


async def send_msg91_sms(phone: str, body: str) -> bool:
    if not settings.sms_enabled or not settings.msg91_auth_key:
        return False

    try:
        mobile = normalize_whatsapp_to(phone)
    except ValueError:
        logger.warning("SMS skipped: invalid phone")
        return False

    params = {
        "authkey": settings.msg91_auth_key,
        "mobiles": mobile,
        "message": body,
        "sender": settings.msg91_sender_id,
        "route": settings.msg91_route,
        "country": "91",
    }
    url = f"https://api.msg91.com/api/sendhttp.php?{urllib.parse.urlencode(params)}"

    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            response = await client.get(url)
            text = (response.text or "").strip()
            if response.status_code >= 400:
                logger.warning("MSG91 HTTP %s: %s", response.status_code, text[:200])
                return False
            if text.isdigit() and len(text) >= 10:
                logger.info("MSG91 queued message id=%s", text[:24])
                return True
            logger.warning("MSG91 unexpected response: %s", text[:200])
            return False
    except httpx.HTTPError as exc:
        logger.warning("MSG91 request failed: %s", exc)
        return False