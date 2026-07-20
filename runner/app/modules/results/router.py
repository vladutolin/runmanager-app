from typing import Annotated
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.results.schemas import ResultCreate, ResultResponse
from app.modules.results.service import ResultService
from app.modules.results.repository import ResultRepository
from app.modules.results.models import Result
from app.modules.events.repository import EventRepository
from app.modules.events.models import Event
from app.modules.registrations.repository import RegistrationRepository
from app.modules.registrations.models import Registration
from app.modules.users.models import User, UserRole
from app.modules.users.dependencies import get_current_user
from app.dependencies import get_db, get_cache
from datetime import timedelta
from app.cache.cache import CacheService

router = APIRouter(prefix="/results", tags=["Results"])


def get_result_service(
    session: Annotated[AsyncSession, Depends(get_db)],
    cache: Annotated[CacheService, Depends(get_cache)],
) -> ResultService:
    return ResultService(
        result_repo=ResultRepository(Result, session),
        event_repo=EventRepository(Event, session),
        registration_repo=RegistrationRepository(Registration, session),
        cache=cache,
    )


@router.post(
    "/events/{event_id}",
    response_model=ResultResponse,
    status_code=status.HTTP_201_CREATED
)
async def add_result(
        event_id: int,
        data: ResultCreate,
        service: Annotated[ResultService, Depends(get_result_service)],
        current_user: Annotated[User, Depends(get_current_user)]
):
    finish_time = timedelta(seconds=data.finish_time_seconds)
    return await service.add_result(event_id=event_id, registration_id=data.registration_id, finish_time=finish_time, organizer=current_user)


@router.post(
    "/events/{event_id}/calculate_places",
    response_model=list[ResultResponse]
)
async def calculate_places(
        event_id: int,
        service: Annotated[ResultService,Depends(get_result_service)],
        current_user: Annotated[User, Depends(get_current_user)]
):
    return await service.calculate_places(event_id=event_id, organizer=current_user)


@router.get(
    "/events/{event_id}",
    response_model=list[ResultResponse],
)
async def get_event_results(
    event_id: int,
    service: Annotated[ResultService, Depends(get_result_service)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    return await service.get_event_results(event_id)


@router.get(
    "/my",
    response_model=list[ResultResponse],
)
async def my_results(
    service: Annotated[ResultService, Depends(get_result_service)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    """Участник смотрит все свои результаты"""
    return await service.result_repo.get_by_user(current_user.id)





















