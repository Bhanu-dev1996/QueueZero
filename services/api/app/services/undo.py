from __future__ import annotations

import time
from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Counter, Token, TokenStatus

UNDO_SECONDS = 5


@dataclass
class TokenSnapshot:
    id: UUID
    status: TokenStatus
    served_at: datetime | None
    alert_sent: bool


@dataclass
class UndoSnapshot:
    counter_current_serving: int
    counter_last_token: int
    tokens: list[TokenSnapshot] = field(default_factory=list)
    expires_at: float = 0.0
    label: str = ""


_undo_by_slug: dict[str, UndoSnapshot] = {}


async def capture_snapshot(session: AsyncSession, counter: Counter) -> UndoSnapshot:
    result = await session.execute(select(Token).where(Token.counter_id == counter.id))
    tokens = [
        TokenSnapshot(
            id=t.id,
            status=t.status,
            served_at=t.served_at,
            alert_sent=t.alert_sent,
        )
        for t in result.scalars().all()
    ]
    return UndoSnapshot(
        counter_current_serving=counter.current_serving_number,
        counter_last_token=counter.last_token_number,
        tokens=tokens,
    )


def store_undo(slug: str, snapshot: UndoSnapshot, label: str) -> None:
    snapshot.label = label
    snapshot.expires_at = time.time() + UNDO_SECONDS
    _undo_by_slug[slug] = snapshot


def peek_undo_label(slug: str) -> str | None:
    snap = _undo_by_slug.get(slug)
    if snap is None or time.time() > snap.expires_at:
        _undo_by_slug.pop(slug, None)
        return None
    return snap.label


async def restore_snapshot(
    session: AsyncSession,
    slug: str,
    counter: Counter,
) -> bool:
    snap = _undo_by_slug.pop(slug, None)
    if snap is None or time.time() > snap.expires_at:
        return False

    counter.current_serving_number = snap.counter_current_serving
    counter.last_token_number = snap.counter_last_token

    by_id = {t.id: t for t in snap.tokens}
    result = await session.execute(select(Token).where(Token.counter_id == counter.id))
    for token in result.scalars().all():
        if token.id not in by_id:
            continue
        prev = by_id[token.id]
        token.status = prev.status
        token.served_at = prev.served_at
        token.alert_sent = prev.alert_sent

    await session.commit()
    return True