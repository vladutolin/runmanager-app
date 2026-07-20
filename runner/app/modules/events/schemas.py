from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field, ConfigDict
from app.modules.events.models import EventStatus
from app.modules.users.schemas import UserResponse


class EventCreate(BaseModel):
    title: str = Field(min_length=3, max_length=255)
    description: str | None = None

    event_date: datetime
    location: str = Field(min_length=3, max_length=500)
    max_runners: int =  Field(gt=0, le=100000)
    distance: Decimal = Field(gt=0, le=1000)


class EventResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    description: str | None

    event_date: datetime
    location: str
    max_runners: int
    distance: Decimal
    status: EventStatus
    organizer: UserResponse
    created_at: datetime

class EventListResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    event_date: datetime
    status: EventStatus

class EventUpdate(BaseModel):
    title: str | None = Field(None, min_length=3, max_length=255)
    description: str | None = None
    event_date: datetime | None = None
    location: str | None = None
    distance: Decimal | None = Field(None, gt=0, le=1000)
    max_runners: int | None = Field(None, gt=0)
