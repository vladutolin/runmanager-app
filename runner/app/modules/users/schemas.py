from pydantic import BaseModel, EmailStr, ConfigDict
from datetime import date, datetime
from app.modules.users.models import UserRole


class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: str
    birth_date: date | None
    gender: str | None


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    role: UserRole
    full_name: str
    birth_date: date | None
    gender: str | None
    created_at: datetime


class UserUpdate(BaseModel):
    full_name: str | None = None
    birth_date: date | None = None
    gender: str | None = None


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"