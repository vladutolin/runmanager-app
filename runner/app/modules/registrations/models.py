from datetime import datetime

from sqlalchemy import String, Integer, Numeric, DateTime, Text, ForeignKey, UniqueConstraint
from sqlalchemy import Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database.base import Base, TimestampMixin
from datetime import datetime
from decimal import Decimal
import enum


class RegistrationStatus(str, enum.Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"
    REJECTED = "rejected"


class Registration(Base, TimestampMixin):
    __tablename__ = "registrations"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    event_id: Mapped[int] = mapped_column(ForeignKey("events.id"))

    status: Mapped[RegistrationStatus] = mapped_column(
        SQLEnum(RegistrationStatus),
        default=RegistrationStatus.PENDING
    )

    bib_number: Mapped[int | None]

    user: Mapped["User"] = relationship("User", lazy="selectin")
    event: Mapped["Event"] = relationship("Event", lazy="selectin")

    __table_args__ = (
        UniqueConstraint("user_id", "event_id", name="uq_user_event"),
    )
