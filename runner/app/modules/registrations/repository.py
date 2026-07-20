from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.repository import BaseRepository
from app.modules.registrations.models import Registration, RegistrationStatus


class RegistrationRepository(BaseRepository[Registration]):

    async def get_by_user_and_event(self, user_id: int, event_id: int):
        query = select(Registration).where(Registration.event_id == event_id, Registration.user_id == user_id)
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

    async def count_confirmed(self, event_id: int) -> int:
        query = select(func.count()).where(Registration.event_id == event_id,
                                           Registration.status == RegistrationStatus.CONFIRMED)
        result = await self.session.execute(query)
        return result.scalar() or 0

    async def get_next_bib_number(self, event_id: int):
        query = (select(func.max(Registration.bib_number))
                 .where(Registration.event_id == event_id)
                 )
        result = await self.session.execute(query)
        max_bib = result.scalar()
        return (max_bib or 0) + 1

    async def get_by_event(self, event_id: int):
        query = select(Registration).where(Registration.event_id == event_id)
        result = await self.session.execute(query)
        return result.scalars().all()

    async def get_by_user(self, user_id: id):
        query = select(Registration).where(Registration.user_id == user_id)
        result = await self.session.execute(query)
        return result.scalars().all()