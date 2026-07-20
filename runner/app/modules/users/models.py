from sqlalchemy import String, Boolean, Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database.base import Base, TimestampMixin
import enum
from datetime import date

class UserRole(str, enum.Enum):
    ATHLETE = "athlete"
    ORGANIZER = "organizer"
    ADMIN = 'admin'


class User(Base, TimestampMixin):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255))
    full_name: Mapped[str] = mapped_column(String(255))

    role: Mapped[UserRole] = mapped_column(
        SQLEnum(UserRole),
        default=UserRole.ATHLETE
    )

    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    birth_date: Mapped[date | None] = mapped_column(nullable=True)
    gender: Mapped[str | None] = mapped_column(String(10), nullable=True)
    events: Mapped[list["Event"]] = relationship(back_populates="organizer", lazy='selectin')
    