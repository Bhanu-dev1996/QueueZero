from datetime import time
from uuid import UUID

from pydantic import BaseModel, Field

from app.models import NotificationChannel, TokenStatus, VenueCategory


class JoinQueueRequest(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    phone: str = Field(min_length=10, max_length=32)
    notification_channel: NotificationChannel = NotificationChannel.whatsapp


class UpdateNotificationChannelRequest(BaseModel):
    notification_channel: NotificationChannel


class TokenPublicView(BaseModel):
    id: UUID
    display_code: str
    status: TokenStatus
    people_ahead: int
    now_serving_code: str | None
    estimated_wait_minutes: int
    venue_name: str
    venue_slug: str
    notification_channel: NotificationChannel
    alert_sent: bool
    confirmation_sent: bool
    two_spots_away: bool


class TokenSummary(BaseModel):
    id: UUID
    display_code: str
    status: TokenStatus
    customer_name: str
    token_number: int


class QueueBoardState(BaseModel):
    venue_slug: str
    venue_name: str
    counter_id: UUID
    now_serving: TokenSummary | None
    next_up: list[TokenSummary]
    waiting: list[TokenSummary]
    on_hold: list[TokenSummary]
    current_serving_number: int
    average_service_minutes: int


class VenuePublicInfo(BaseModel):
    slug: str
    name: str
    category: VenueCategory
    is_open: bool
    accepting_joins: bool
    closed_reason: str | None = None
    opens_at: str | None = None
    closes_at: str | None = None
    timezone: str
    average_service_minutes: int


class CreateVenueRequest(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    slug: str = Field(min_length=2, max_length=80, pattern=r"^[a-z0-9][a-z0-9-]*[a-z0-9]$")
    category: VenueCategory = VenueCategory.clinic
    average_service_minutes: int = Field(default=8, ge=1, le=120)
    timezone: str = "Asia/Kolkata"
    opens_at: str | None = Field(default=None, description="HH:MM 24h")
    closes_at: str | None = Field(default=None, description="HH:MM 24h")


class UpdateVenueRequest(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=200)
    is_open: bool | None = None
    average_service_minutes: int | None = Field(default=None, ge=1, le=120)
    timezone: str | None = None
    opens_at: str | None = None
    closes_at: str | None = None


class VenueOwnerInfo(VenuePublicInfo):
    pass


def parse_hhmm(value: str | None) -> time | None:
    if value is None or value.strip() == "":
        return None
    parts = value.strip().split(":")
    if len(parts) != 2:
        raise ValueError("Time must be HH:MM")
    h, m = int(parts[0]), int(parts[1])
    if not (0 <= h <= 23 and 0 <= m <= 59):
        raise ValueError("Invalid time")
    return time(hour=h, minute=m)


class UndoHint(BaseModel):
    label: str
    expires_in_seconds: int = 5


class QueueActionResponse(BaseModel):
    board: QueueBoardState
    undo: UndoHint | None = None


class VenueQrKitInfo(BaseModel):
    slug: str
    name: str
    join_path: str
    join_url: str