"""Seed demo venue for local dev. Idempotent."""

import asyncio
import uuid
from datetime import time

from sqlalchemy import select

from app.db import async_session_factory
from app.models import Counter, Venue, VenueCategory

DEMO_SLUG = "clinic-kukatpally-01"


async def seed() -> None:
    async with async_session_factory() as session:
        existing = await session.execute(select(Venue).where(Venue.slug == DEMO_SLUG))
        if existing.scalar_one_or_none() is not None:
            print(f"Seed skipped: venue {DEMO_SLUG} already exists")
            return

        venue = Venue(
            id=uuid.uuid4(),
            slug=DEMO_SLUG,
            name="Demo Clinic Kukatpally",
            category=VenueCategory.clinic,
            average_service_minutes=8,
            is_open=True,
            timezone="Asia/Kolkata",
            opens_at=time(9, 0),
            closes_at=time(18, 0),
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
        print(f"Seeded venue slug={DEMO_SLUG}")


def main() -> None:
    asyncio.run(seed())


if __name__ == "__main__":
    main()