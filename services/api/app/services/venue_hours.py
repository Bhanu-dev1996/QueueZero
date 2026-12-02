from __future__ import annotations

from datetime import datetime, time
from zoneinfo import ZoneInfo

from app.models import Venue


def _time_in_window(now: time, opens: time, closes: time) -> bool:
    if opens <= closes:
        return opens <= now < closes
    return now >= opens or now < closes


def join_availability(venue: Venue) -> tuple[bool, str | None]:
    """Whether customers may join now (manual is_open + optional daily hours)."""
    if not venue.is_open:
        return False, "This venue is closed right now."

    if venue.opens_at is None or venue.closes_at is None:
        return True, None

    try:
        tz = ZoneInfo(venue.timezone or "Asia/Kolkata")
    except Exception:
        tz = ZoneInfo("Asia/Kolkata")

    now = datetime.now(tz).time()
    if _time_in_window(now, venue.opens_at, venue.closes_at):
        return True, None

    o = venue.opens_at.strftime("%H:%M")
    c = venue.closes_at.strftime("%H:%M")
    return False, f"Open hours are {o}–{c} ({venue.timezone}). Please come back then."