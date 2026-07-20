from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field, ConfigDict
from app.modules.events.models import EventStatus
from app.modules.events.schemas import EventListResponse
from app.modules.users.schemas import UserResponse
from app.modules.registrations.models import Registration, RegistrationStatus


class RegistrationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    status: RegistrationStatus
    bib_number: int | None
    user: UserResponse
    event: EventListResponse
    created_at: datetime


class RegistrationShortResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    status: RegistrationStatus
    bib_number: int | None
    user: UserResponse
    created_at: datetime

