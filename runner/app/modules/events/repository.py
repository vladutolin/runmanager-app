from sqlalchemy import select
from app.database.repository import BaseRepository
from app.modules.events.models import Event, EventStatus


class EventRepository(BaseRepository[Event]):

    async def get_by_organizer(self, organizer_id: int):
        query = select(Event).where(Event.organizer_id == organizer_id)
        result = await self.session.execute(query)
        return result.scalars().all()

    async def get_published(self, skip: int = 0, limit: int = 20):
        query = (
            select(Event)
            .where(Event.status == EventStatus.PUBLISHED)
            .offset(skip)
            .limit(limit)
            .order_by(Event.event_date)
        )
        result = await self.session.execute(query)
        return result.scalars().all()

    async def count_runners(self, event_id: int):
        pass
