from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models import Counter, NotificationChannel, Token, TokenStatus, Venue
from app.services import notifications


def is_two_spot_eligible(token_number: int, current_serving: int) -> bool:
    if current_serving <= 0:
        return False
    return token_number - current_serving <= 2


async def process_two_spot_alerts(
    session: AsyncSession,
    venue: Venue,
    counter: Counter,
) -> int:
    """Send at-most-once 2-spot alerts for eligible waiting tokens."""
    if counter.current_serving_number <= 0:
        return 0

    result = await session.execute(
        select(Token).where(
            and_(
                Token.counter_id == counter.id,
                Token.status.in_([TokenStatus.waiting, TokenStatus.alerted]),
                Token.alert_sent.is_(False),
            )
        )
    )
    tokens = list(result.scalars().all())
    sent = 0

    for token in tokens:
        if not is_two_spot_eligible(token.token_number, counter.current_serving_number):
            continue

        ok = await notifications.send_two_spot_alert(token, venue.slug, venue.name)
        token.alert_sent = True
        token.status = TokenStatus.alerted
        sent += 1
        if not ok and token.notification_channel.value != "browser":
            pass  # still mark sent to avoid spam (idempotency); channel browser relies on UI

    if sent:
        await session.commit()
    return sent


async def send_join_confirmation(session: AsyncSession, token: Token, venue: Venue) -> None:
    if token.confirmation_sent:
        return
    ok = await notifications.send_confirmation(token, venue.slug, venue.name)
    browser_or_dev = token.notification_channel == NotificationChannel.browser or (
        not settings.whatsapp_enabled
        and token.notification_channel == NotificationChannel.whatsapp
    )
    if ok or browser_or_dev:
        token.confirmation_sent = True
        await session.commit()