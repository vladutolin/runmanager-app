from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm

from app.modules.events.schemas import EventCreate, EventUpdate, EventResponse, EventListResponse
from app.modules.events.service import EventService
from app.modules.users.dependencies import get_current_user
from app.modules.users.models import User, UserRole
from app.modules.events.models import Event
from app.dependencies import get_event_service
from app.core.security import create_access_token
from app.core.exceptions import NotFoundError, BadRequestError, ForbiddenError

router = APIRouter(
    prefix="/events",
    tags=["Events"]
)


@router.post("", response_model=EventResponse, status_code=status.HTTP_201_CREATED)
async def create_event(data: EventCreate, user: Annotated[User, Depends(get_current_user)],
                       service: Annotated[EventService, Depends(get_event_service)]):
    if user.role == UserRole.ATHLETE:
        raise ForbiddenError('Нельзя')
    return await service.create_event(data, user.id)


@router.patch(
    "/{event_id}", response_model=EventResponse
)
async def update_event(event_id: int, data: EventUpdate, user: Annotated[User, Depends(get_current_user)],
                       service: Annotated[EventService, Depends(get_event_service)]):

    return await service.update(event_id=event_id,
                                user_id=user.id,
                                data=data)


@router.post(
    "/{event_id}/publish", response_model=EventResponse
)
async def publish_event(event_id: int, user: Annotated[User, Depends(get_current_user)],
                        service: Annotated[EventService, Depends(get_event_service)]):

    return await service.publish(event_id=event_id,
                                 usr_id=user.id)



@router.post(
    "/{event_id}/start", response_model=EventResponse
)
async def start_event(event_id: int, user: Annotated[User, Depends(get_current_user)],
                        service: Annotated[EventService, Depends(get_event_service)]):

    return await service.start(event_id=event_id,
                               user_id=user.id)



@router.post(
    "/{event_id}/finish", response_model=EventResponse
)
async def finish_event(event_id: int, user: Annotated[User, Depends(get_current_user)],
                        service: Annotated[EventService, Depends(get_event_service)]):

    return await service.finish(event_id=event_id,
                                user_id=user.id)



@router.post(
    "/{event_id}/cancel", response_model=EventResponse
)
async def cancel_event(event_id: int, user: Annotated[User, Depends(get_current_user)],
                       service: Annotated[EventService, Depends(get_event_service)]):

    return await service.cancel(event_id=event_id,
                                user_id=user.id)



@router.get("", response_model=list[EventListResponse])
async def event_list(service: Annotated[EventService, Depends(get_event_service)]):
    return await service.repository.get_all()


@router.get('/{event_id}', response_model=EventResponse)
async def event_detail(event_id: int, service: Annotated[EventService, Depends(get_event_service)]):
    return await service.repository.get_by_id(event_id)
