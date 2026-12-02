import enum
import uuid
from datetime import datetime, time

from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, Integer, String, Text, Time, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class VenueCategory(str, enum.Enum):
    clinic = "clinic"
    lab = "lab"
    salon = "salon"


class TokenStatus(str, enum.Enum):
    waiting = "waiting"
    alerted = "alerted"
    serving = "serving"
    held = "held"
    done = "done"
    no_show = "no_show"
    left = "left"


class NotificationChannel(str, enum.Enum):
    whatsapp = "whatsapp"
    sms = "sms"
    browser = "browser"


class Venue(Base):
    __tablename__ = "venues"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    slug: Mapped[str] = mapped_column(String(80), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(200))
    category: Mapped[VenueCategory] = mapped_column(Enum(VenueCategory, name="venue_category"))
    average_service_minutes: Mapped[int] = mapped_column(Integer, default=8)
    is_open: Mapped[bool] = mapped_column(Boolean, default=True)
    timezone: Mapped[str] = mapped_column(String(64), default="Asia/Kolkata")
    opens_at: Mapped[time | None] = mapped_column(Time(), nullable=True)
    closes_at: Mapped[time | None] = mapped_column(Time(), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    counters: Mapped[list["Counter"]] = relationship(back_populates="venue")


class Counter(Base):
    __tablename__ = "counters"
    __table_args__ = (UniqueConstraint("venue_id", "name", name="uq_counter_venue_name"),)

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    venue_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("venues.id", ondelete="CASCADE"), index=True)
    name: Mapped[str] = mapped_column(String(120), default="Main")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    last_token_number: Mapped[int] = mapped_column(Integer, default=0)
    current_serving_number: Mapped[int] = mapped_column(Integer, default=0)

    venue: Mapped["Venue"] = relationship(back_populates="counters")
    tokens: Mapped[list["Token"]] = relationship(back_populates="counter")


class Token(Base):
    __tablename__ = "tokens"
    __table_args__ = (UniqueConstraint("counter_id", "token_number", name="uq_token_counter_number"),)

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    venue_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("venues.id", ondelete="CASCADE"), index=True)
    counter_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("counters.id", ondelete="CASCADE"), index=True)
    token_number: Mapped[int] = mapped_column(Integer)
    display_code: Mapped[str] = mapped_column(String(20))
    status: Mapped[TokenStatus] = mapped_column(
        Enum(TokenStatus, name="token_status"), default=TokenStatus.waiting, index=True
    )
    customer_name: Mapped[str] = mapped_column(String(200))
    phone: Mapped[str] = mapped_column(String(32))
    notification_channel: Mapped[NotificationChannel] = mapped_column(
        Enum(NotificationChannel, name="notification_channel"),
        default=NotificationChannel.whatsapp,
    )
    alert_sent: Mapped[bool] = mapped_column(Boolean, default=False)
    confirmation_sent: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    served_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    counter: Mapped["Counter"] = relationship(back_populates="tokens")