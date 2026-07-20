from app.modules.events.repository import EventRepository
from app.modules.events.models import Event, EventStatus
from app.modules.events.schemas import EventCreate, EventUpdate
from app.modules.users.models import User
from app.core.exceptions import NotFoundError, ForbiddenError, BadRequestError


class EventService:
    def __init__(self, repository: EventRepository):
        self.repository = repository

    async def create_event(self, data: EventCreate, organizer_id: int) -> Event:
        event = Event(
            **data.model_dump(),
            organizer_id=organizer_id,
            status=EventStatus.DRAFT
        )
        return await self.repository.create(event)

    async def get_or_raise(self, event_id: int) -> Event:
        event = await self.repository.get_by_id(event_id)
        if not event:
            raise NotFoundError(f"Забег #{event_id} не найден")
        return event

    async def update(self, event_id: int, user_id: int, data: EventUpdate) -> Event:
        event = await self.get_or_raise(event_id)
        self._chech_owner(event, user_id)

        if event.status != EventStatus.DRAFT:
            raise BadRequestError("Нельзя редактировать")
        update_data = data.model_dump(exclude_unset=True)

        for field, value in update_data.items():
            setattr(event, field, value)

        await self.repository.session.commit()
        await self.repository.session.refresh(event)
        return event

    async def publish(self, event_id: int, usr_id: int) -> Event:
        event = await self.get_or_raise(event_id)
        self._chech_owner(event, usr_id)
        if event.status != EventStatus.DRAFT:
            raise BadRequestError("Уже опубликован")

        event.status = EventStatus.PUBLISHED
        await self.repository.session.commit()
        await self.repository.session.refresh(event)
        return event

    async def start(self, event_id: int, user_id: int) -> Event:
        event = await self.get_or_raise(event_id)
        self._chech_owner(event, user_id)
        if event.status != EventStatus.PUBLISHED:
            raise BadRequestError("Можно начать только опубликованный забег")
        event.status = EventStatus.ONGOING
        await self.repository.session.commit()
        await self.repository.session.refresh(event)
        return event

    async def finish(self, event_id: int, user_id: int) -> Event:
        event = await self.get_or_raise(event_id)
        self._chech_owner(event, user_id)
        if event.status != EventStatus.ONGOING:
            raise BadRequestError("Можно завершить только начатый забег")
        event.status = EventStatus.FINISHED
        await self.repository.session.commit()
        await self.repository.session.refresh(event)
        return event

    async def cancel(self, event_id: int, user_id: int) -> Event:
        event = await self.get_or_raise(event_id)
        self._chech_owner(event, user_id)
        if event.status == EventStatus.FINISHED:
            raise BadRequestError("Забег уже завершен")
        event.status = EventStatus.CANCELLED
        await self.repository.session.commit()
        await self.repository.session.refresh(event)
        return event
    
    def _chech_owner(self, event: Event, user_id: int):
        if event.organizer_id != user_id:
            raise ForbiddenError("Вы не являетесь организатором этого забега")
