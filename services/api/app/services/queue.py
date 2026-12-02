from __future__ import annotations

import re
from datetime import datetime, timezone
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import Counter, NotificationChannel, Token, TokenStatus, Venue
from app.schemas import JoinQueueRequest, QueueBoardState, TokenPublicView, TokenSummary, VenuePublicInfo
from app.realtime import channel_for_venue, publish
from app.services.alerts import is_two_spot_eligible, process_two_spot_alerts, send_join_confirmation
from app.services import notifications
from app.services.undo import capture_snapshot, restore_snapshot, store_undo
from app.services.venue_hours import join_availability

_PHONE_RE = re.compile(r"^\+?[0-9]{10,15}$")

_ACTIVE_QUEUE_STATUSES = (TokenStatus.waiting, TokenStatus.alerted, TokenStatus.serving)


def display_code(n: int) -> str:
    return f"T-{n}"


def normalize_phone(phone: str) -> str:
    cleaned = re.sub(r"[\s\-]", "", phone.strip())
    if not _PHONE_RE.match(cleaned):
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Invalid phone number")
    return cleaned


async def get_venue_by_slug(session: AsyncSession, slug: str) -> Venue:
    result = await session.execute(
        select(Venue).where(Venue.slug == slug).options(selectinload(Venue.counters))
    )
    venue = result.scalar_one_or_none()
    if venue is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Venue not found")
    return venue


def primary_counter(venue: Venue) -> Counter:
    active = [c for c in venue.counters if c.is_active]
    if not active:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="No active counter")
    return active[0]


async def join_queue(session: AsyncSession, slug: str, body: JoinQueueRequest) -> Token:
    venue = await get_venue_by_slug(session, slug)
    ok, reason = join_availability(venue)
    if not ok:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=reason or "Venue is closed")
    counter = primary_counter(venue)
    phone = normalize_phone(body.phone)

    dup = await session.execute(
        select(Token.id).where(
            and_(
                Token.counter_id == counter.id,
                Token.phone == phone,
                Token.status.in_(_ACTIVE_QUEUE_STATUSES),
            )
        )
    )
    if dup.scalar_one_or_none() is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This phone already has an active token. Open your pass or leave first.",
        )

    counter.last_token_number += 1
    number = counter.last_token_number
    token = Token(
        venue_id=venue.id,
        counter_id=counter.id,
        token_number=number,
        display_code=display_code(number),
        status=TokenStatus.waiting,
        customer_name=body.name.strip(),
        phone=phone,
        notification_channel=body.notification_channel,
    )
    session.add(token)
    await session.commit()
    await session.refresh(token)

    await send_join_confirmation(session, token, venue)
    await _after_queue_change(session, venue, slug)
    return token


def people_ahead(token_number: int, current_serving: int, status: TokenStatus) -> int:
    if status in (TokenStatus.done, TokenStatus.no_show, TokenStatus.held, TokenStatus.left):
        return 0
    if current_serving <= 0:
        return max(0, token_number - 1)
    return max(0, token_number - current_serving - 1)


async def build_token_public_view(session: AsyncSession, token_id: UUID) -> TokenPublicView:
    result = await session.execute(
        select(Token, Venue, Counter)
        .join(Venue, Token.venue_id == Venue.id)
        .join(Counter, Token.counter_id == Counter.id)
        .where(Token.id == token_id)
    )
    row = result.one_or_none()
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Token not found")
    token, venue, counter = row
    ahead = people_ahead(token.token_number, counter.current_serving_number, token.status)
    now_serving = (
        display_code(counter.current_serving_number) if counter.current_serving_number > 0 else None
    )
    two_spots = is_two_spot_eligible(token.token_number, counter.current_serving_number)
    return TokenPublicView(
        id=token.id,
        display_code=token.display_code,
        status=token.status,
        people_ahead=ahead,
        now_serving_code=now_serving,
        estimated_wait_minutes=ahead * venue.average_service_minutes,
        venue_name=venue.name,
        venue_slug=venue.slug,
        notification_channel=token.notification_channel,
        alert_sent=token.alert_sent,
        confirmation_sent=token.confirmation_sent,
        two_spots_away=two_spots or token.alert_sent,
    )


def to_summary(token: Token) -> TokenSummary:
    return TokenSummary(
        id=token.id,
        display_code=token.display_code,
        status=token.status,
        customer_name=token.customer_name,
        token_number=token.token_number,
    )


async def load_board(session: AsyncSession, slug: str) -> QueueBoardState:
    venue = await get_venue_by_slug(session, slug)
    counter = primary_counter(venue)
    result = await session.execute(
        select(Token)
        .where(Token.counter_id == counter.id)
        .order_by(Token.token_number.asc())
    )
    tokens = list(result.scalars().all())
    serving = next((t for t in tokens if t.status == TokenStatus.serving), None)
    waiting = [t for t in tokens if t.status in (TokenStatus.waiting, TokenStatus.alerted)]
    on_hold = [t for t in tokens if t.status in (TokenStatus.held, TokenStatus.no_show)]

    current = counter.current_serving_number
    next_up: list[Token] = []
    for t in waiting:
        if current > 0 and t.token_number - current <= 2:
            next_up.append(t)
    waiting_only = [t for t in waiting if t not in next_up]

    return QueueBoardState(
        venue_slug=venue.slug,
        venue_name=venue.name,
        counter_id=counter.id,
        now_serving=to_summary(serving) if serving else None,
        next_up=[to_summary(t) for t in next_up],
        waiting=[to_summary(t) for t in waiting_only],
        on_hold=[to_summary(t) for t in on_hold],
        current_serving_number=counter.current_serving_number,
        average_service_minutes=venue.average_service_minutes,
    )


async def _after_queue_change(session: AsyncSession, venue: Venue, slug: str) -> None:
    venue = await get_venue_by_slug(session, slug)
    counter = primary_counter(venue)
    await process_two_spot_alerts(session, venue, counter)
    await publish(channel_for_venue(venue.id), {"event": "queue_updated", "venue_slug": slug})


async def update_notification_channel(
    session: AsyncSession,
    token_id: UUID,
    channel: NotificationChannel,
) -> TokenPublicView:
    result = await session.execute(select(Token).where(Token.id == token_id))
    token = result.scalar_one_or_none()
    if token is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Token not found")
    token.notification_channel = channel
    await session.commit()
    return await build_token_public_view(session, token_id)


async def call_next(session: AsyncSession, slug: str) -> tuple[QueueBoardState, str]:
    venue = await get_venue_by_slug(session, slug)
    counter = primary_counter(venue)
    undo_snap = await capture_snapshot(session, counter)

    if counter.current_serving_number > 0:
        result = await session.execute(
            select(Token).where(
                and_(
                    Token.counter_id == counter.id,
                    Token.token_number == counter.current_serving_number,
                    Token.status == TokenStatus.serving,
                )
            )
        )
        current = result.scalar_one_or_none()
        if current is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Complete or skip the current token before calling next",
            )

    result = await session.execute(
        select(Token)
        .where(
            and_(
                Token.counter_id == counter.id,
                Token.status.in_([TokenStatus.waiting, TokenStatus.alerted]),
            )
        )
        .order_by(Token.token_number.asc())
        .limit(1)
    )
    nxt = result.scalar_one_or_none()
    if nxt is None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="No waiting tokens")

    nxt.status = TokenStatus.serving
    counter.current_serving_number = nxt.token_number
    await session.commit()
    label = f"Called {nxt.display_code}"
    store_undo(slug, undo_snap, label)
    await session.refresh(venue)
    await _after_queue_change(session, venue, slug)
    return await load_board(session, slug), label


async def mark_done(session: AsyncSession, slug: str) -> tuple[QueueBoardState, str]:
    venue = await get_venue_by_slug(session, slug)
    counter = primary_counter(venue)
    undo_snap = await capture_snapshot(session, counter)
    if counter.current_serving_number <= 0:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="No token is being served")

    result = await session.execute(
        select(Token).where(
            and_(
                Token.counter_id == counter.id,
                Token.token_number == counter.current_serving_number,
            )
        )
    )
    token = result.scalar_one_or_none()
    if token is None or token.status != TokenStatus.serving:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="No serving token")

    token.status = TokenStatus.done
    token.served_at = datetime.now(timezone.utc)
    counter.current_serving_number = 0
    await session.commit()
    label = f"Marked {token.display_code} done"
    store_undo(slug, undo_snap, label)
    await _after_queue_change(session, venue, slug)
    return await load_board(session, slug), label


async def mark_no_show(session: AsyncSession, slug: str) -> tuple[QueueBoardState, str]:
    venue = await get_venue_by_slug(session, slug)
    counter = primary_counter(venue)
    undo_snap = await capture_snapshot(session, counter)
    if counter.current_serving_number <= 0:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="No token is being served")

    result = await session.execute(
        select(Token).where(
            and_(
                Token.counter_id == counter.id,
                Token.token_number == counter.current_serving_number,
            )
        )
    )
    token = result.scalar_one_or_none()
    if token is None or token.status != TokenStatus.serving:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="No serving token")

    token.status = TokenStatus.held
    counter.current_serving_number = 0
    await session.commit()
    label = f"Marked {token.display_code} no-show"
    store_undo(slug, undo_snap, label)
    await _after_queue_change(session, venue, slug)
    return await load_board(session, slug), label


async def reinstate_token(
    session: AsyncSession, slug: str, token_id: UUID
) -> tuple[QueueBoardState, str]:
    venue = await get_venue_by_slug(session, slug)
    counter = primary_counter(venue)
    undo_snap = await capture_snapshot(session, counter)
    result = await session.execute(
        select(Token).where(and_(Token.id == token_id, Token.venue_id == venue.id))
    )
    token = result.scalar_one_or_none()
    if token is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Token not found")
    if token.status not in (TokenStatus.held, TokenStatus.no_show):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Token is not on hold")

    token.status = TokenStatus.waiting
    await session.commit()
    label = f"Reinstated {token.display_code}"
    store_undo(slug, undo_snap, label)
    await _after_queue_change(session, venue, slug)
    return await load_board(session, slug), label


async def undo_last_action(session: AsyncSession, slug: str) -> QueueBoardState:
    venue = await get_venue_by_slug(session, slug)
    counter = primary_counter(venue)
    restored = await restore_snapshot(session, slug, counter)
    if not restored:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Nothing to undo or the window expired",
        )
    await _after_queue_change(session, venue, slug)
    return await load_board(session, slug)


async def venue_info(session: AsyncSession, slug: str) -> VenuePublicInfo:
    venue = await get_venue_by_slug(session, slug)
    accepting, closed_reason = join_availability(venue)
    return VenuePublicInfo(
        slug=venue.slug,
        name=venue.name,
        category=venue.category,
        is_open=venue.is_open,
        accepting_joins=accepting,
        closed_reason=closed_reason,
        opens_at=venue.opens_at.strftime("%H:%M") if venue.opens_at else None,
        closes_at=venue.closes_at.strftime("%H:%M") if venue.closes_at else None,
        timezone=venue.timezone,
        average_service_minutes=venue.average_service_minutes,
    )


async def leave_queue(session: AsyncSession, token_id: UUID) -> TokenPublicView:
    result = await session.execute(
        select(Token, Venue).join(Venue, Token.venue_id == Venue.id).where(Token.id == token_id)
    )
    row = result.one_or_none()
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Token not found")
    token, venue = row
    if token.status not in (TokenStatus.waiting, TokenStatus.alerted):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You can only leave while waiting in line",
        )

    token.status = TokenStatus.left
    await session.commit()
    await _after_queue_change(session, venue, venue.slug)
    return await build_token_public_view(session, token_id)


async def rejoin_queue(session: AsyncSession, token_id: UUID) -> Token:
    result = await session.execute(
        select(Token, Venue).join(Venue, Token.venue_id == Venue.id).where(Token.id == token_id)
    )
    row = result.one_or_none()
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Token not found")
    old, venue = row
    if old.status != TokenStatus.left:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Only left tokens can rejoin")

    venue = await get_venue_by_slug(session, venue.slug)
    ok, reason = join_availability(venue)
    if not ok:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=reason or "Venue is closed")

    counter = primary_counter(venue)
    dup = await session.execute(
        select(Token.id).where(
            and_(
                Token.counter_id == counter.id,
                Token.phone == old.phone,
                Token.status.in_(_ACTIVE_QUEUE_STATUSES),
            )
        )
    )
    if dup.scalar_one_or_none() is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Already in queue")

    counter.last_token_number += 1
    number = counter.last_token_number
    token = Token(
        venue_id=venue.id,
        counter_id=counter.id,
        token_number=number,
        display_code=display_code(number),
        status=TokenStatus.waiting,
        customer_name=old.customer_name,
        phone=old.phone,
        notification_channel=old.notification_channel,
    )
    session.add(token)
    await session.commit()
    await session.refresh(token)
    await send_join_confirmation(session, token, venue)
    await _after_queue_change(session, venue, venue.slug)
    return token


async def recall_current(session: AsyncSession, slug: str) -> tuple[QueueBoardState, str]:
    venue = await get_venue_by_slug(session, slug)
    counter = primary_counter(venue)
    if counter.current_serving_number <= 0:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="No token is being served")

    result = await session.execute(
        select(Token).where(
            and_(
                Token.counter_id == counter.id,
                Token.token_number == counter.current_serving_number,
                Token.status == TokenStatus.serving,
            )
        )
    )
    token = result.scalar_one_or_none()
    if token is None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="No serving token")

    ok = await notifications.send_recall(token, venue.slug, venue.name)
    label = f"Recalled {token.display_code}" + ("" if ok else " (delivery may have failed)")
    return await load_board(session, slug), label