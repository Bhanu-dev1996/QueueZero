from __future__ import annotations

import uuid

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Counter, Venue
from app.schemas import CreateVenueRequest, UpdateVenueRequest, VenueOwnerInfo, parse_hhmm
from app.services import queue as queue_service
from app.services.venue_hours import join_availability


async def create_venue(session: AsyncSession, body: CreateVenueRequest) -> VenueOwnerInfo:
    existing = await session.execute(select(Venue).where(Venue.slug == body.slug))
    if existing.scalar_one_or_none() is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Slug already exists")

    try:
        opens = parse_hhmm(body.opens_at)
        closes = parse_hhmm(body.closes_at)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc

    venue = Venue(
        id=uuid.uuid4(),
        slug=body.slug,
        name=body.name.strip(),
        category=body.category,
        average_service_minutes=body.average_service_minutes,
        is_open=True,
        timezone=body.timezone.strip() or "Asia/Kolkata",
        opens_at=opens,
        closes_at=closes,
    )
    counter = Counter(
        id=uuid.uuid4(),
        venue_id=venue.id,
        name="Main",
        is_active=True,
    )
    session.add(venue)
    session.add(counter)
    await session.commit()
    return await venue_owner_info(session, venue.slug)


async def update_venue(session: AsyncSession, slug: str, body: UpdateVenueRequest) -> VenueOwnerInfo:
    venue = await queue_service.get_venue_by_slug(session, slug)
    if body.name is not None:
        venue.name = body.name.strip()
    if body.is_open is not None:
        venue.is_open = body.is_open
    if body.average_service_minutes is not None:
        venue.average_service_minutes = body.average_service_minutes
    if body.timezone is not None:
        venue.timezone = body.timezone.strip() or "Asia/Kolkata"
    if body.opens_at is not None or body.closes_at is not None:
        try:
            if body.opens_at is not None:
                venue.opens_at = parse_hhmm(body.opens_at if body.opens_at != "" else None)
            if body.closes_at is not None:
                venue.closes_at = parse_hhmm(body.closes_at if body.closes_at != "" else None)
        except ValueError as exc:
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
    await session.commit()
    return await venue_owner_info(session, slug)


async def venue_owner_info(session: AsyncSession, slug: str) -> VenueOwnerInfo:
    info = await queue_service.venue_info(session, slug)
    return VenueOwnerInfo(**info.model_dump())