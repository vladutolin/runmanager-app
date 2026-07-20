from pydantic import BaseModel, ConfigDict, Field
from datetime import timedelta, datetime
from app.modules.results.models import AgeCategory
from app.modules.registrations.schemas import RegistrationShortResponse


class ResultCreate(BaseModel):
    registration_id: int
    # Время в секундах — удобнее передавать числом чем timedelta
    finish_time_seconds: int = Field(gt=0, description="Финишное время в секундах")


class ResultResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    finish_time: timedelta
    absolute_place: int | None
    category_place: int | None
    age_category: AgeCategory | None
    registration: RegistrationShortResponse
    created_at: datetime