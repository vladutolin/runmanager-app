from typing import Annotated
from fastapi import APIRouter, Depends, status, Query

from app.modules.registrations.schemas import (
    RegistrationResponse,
    RegistrationShortResponse,
)
from app.modules.registrations.service import RegistrationService
from app.modules.registrations.repository import RegistrationRepository
from app.modules.events.repository import EventRepository
from app.modules.events.models import Event
from app.modules.registrations.models import Registration
from app.modules.users.models import User, UserRole
from app.modules.users.dependencies import get_current_user
from app.dependencies import get_db
from sqlalchemy.ext.asyncio import AsyncSession


router = APIRouter(prefix="/registrations", tags=["Registrations"])


def get_registration_service(
        seession: Annotated[AsyncSession, Depends(get_db)]
):
    registration_repo = RegistrationRepository(Registration, seession)
    event_repo = EventRepository(Event, seession)
    return RegistrationService(registration_repo, event_repo)


@router.post(
    "/events/{event_id}",
    response_model=RegistrationResponse,
    status_code=status.HTTP_201_CREATED
)
async def register_for_event(
        event_id: int,
        service: Annotated[RegistrationService, Depends(get_registration_service)],
        current_user: Annotated[User, Depends(get_current_user)]
):
    return await service.register(event_id, current_user)


@router.post(
    "/{registrations_id}/cancel",
    response_model=RegistrationResponse,
)
async def cancel_registration(
        registration_id: int,
        service: Annotated[RegistrationService, Depends(get_registration_service)],
        current_user: Annotated[User, Depends(get_current_user)]
):
    return await service.cancel(registration_id, current_user)


@router.post(
    "/{registration_id}/confirm",
    response_model=RegistrationResponse,
)
async def confirm_registration(
    registration_id: int,
    service: Annotated[RegistrationService, Depends(get_registration_service)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    return await service.confirm(registration_id, current_user)


@router.get(
    "/my",
    response_model=list[RegistrationResponse],
)
async def my_registrations(
    service: Annotated[RegistrationService, Depends(get_registration_service)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    return await service.registration_repo.get_by_user(current_user.id)


@router.get(
    "/events/{event_id}",
    response_model=list[RegistrationShortResponse],
)
async def event_registrations(
    event_id: int,
    service: Annotated[RegistrationService, Depends(get_registration_service)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    return await service.registration_repo.get_by_event(event_id)