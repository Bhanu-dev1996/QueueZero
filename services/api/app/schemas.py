from datetime import datetime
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
    average_service_minutes: int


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