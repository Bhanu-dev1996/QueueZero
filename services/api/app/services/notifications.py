import logging

from urllib.parse import quote

from app.config import settings
from app.models import NotificationChannel, Token
from app.services.sms_msg91 import send_msg91_sms
from app.services.whatsapp_cloud import send_whatsapp_text

logger = logging.getLogger("queuezero.notifications")


def _queue_link(slug: str, token_id: str) -> str:
    base = settings.customer_web_base_url.rstrip("/")
    return f"{base}/q/{quote(slug)}?token={token_id}"


async def send_confirmation(token: Token, venue_slug: str, venue_name: str) -> bool:
    link = _queue_link(venue_slug, str(token.id))
    body = (
        f"{venue_name}: your token is {token.display_code}. "
        f"Track your queue: {link}"
    )
    return await _dispatch(token, "confirmation", body)


async def send_recall(token: Token, venue_slug: str, venue_name: str) -> bool:
    link = _queue_link(venue_slug, str(token.id))
    body = (
        f"{venue_name}: {token.display_code} — please proceed to the counter now. {link}"
    )
    return await _dispatch(token, "recall", body)


async def send_two_spot_alert(token: Token, venue_slug: str, venue_name: str) -> bool:
    link = _queue_link(venue_slug, str(token.id))
    body = (
        f"{venue_name}: {token.display_code} — you're about 2 spots away. "
        f"Please head over. {link}"
    )
    return await _dispatch(token, "two_spot_alert", body)


async def _dispatch(token: Token, kind: str, body: str) -> bool:
    channel = token.notification_channel
    logger.info(
        "[%s] channel=%s phone=%s token=%s",
        kind,
        channel.value,
        token.phone,
        token.display_code,
    )

    if channel == NotificationChannel.browser:
        return True

    whatsapp_ok = await _send_whatsapp(token.phone, body)
    if channel == NotificationChannel.whatsapp:
        if whatsapp_ok:
            return True
        return await _send_sms(token.phone, body)

    if channel == NotificationChannel.sms:
        return await _send_sms(token.phone, body)

    return False


async def _send_whatsapp(phone: str, body: str) -> bool:
    if not settings.whatsapp_enabled:
        logger.info("(dev) WhatsApp disabled — set WHATSAPP_ENABLED=true to send")
        return True
    return await send_whatsapp_text(phone, body)


async def _send_sms(phone: str, body: str) -> bool:
    if not settings.sms_enabled:
        logger.info("(dev) SMS not configured — WhatsApp fallback skipped")
        return False
    if settings.msg91_auth_key:
        return await send_msg91_sms(phone, body)
    logger.info("(dev) SMS enabled but MSG91_AUTH_KEY missing — stub to %s", phone)
    return False