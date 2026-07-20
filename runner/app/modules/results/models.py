import enum
from sqlalchemy import Enum as SQLEnum, UniqueConstraint
from datetime import timedelta
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, Integer
from app.database.base import Base, TimestampMixin


class AgeCategory(str, enum.Enum):
    U18 = "under_18"
    A18_39 = "18_39"
    A40_49 = "40_49"
    A50_59 = "50_59"
    A60_PLUS = "60_plus"


class Result(Base, TimestampMixin):
    __tablename__ = "results"

    id: Mapped[int] = mapped_column(primary_key=True)

    registration_id: Mapped[int] = mapped_column(ForeignKey("registrations.id"))

    event_id: Mapped[int] = mapped_column(ForeignKey('events.id'))

    finish_time: Mapped[timedelta]

    absolute_place: Mapped[int | None]
    category_place: Mapped[int | None]
    age_category: Mapped[AgeCategory | None] = mapped_column(SQLEnum(AgeCategory), nullable=True)

    registration: Mapped['Registration'] = relationship("Registration", lazy='joined')

    __table_args__ = (
        UniqueConstraint(
            "registration_id", "event_id", name="uq_result_registration_event"
        ),)