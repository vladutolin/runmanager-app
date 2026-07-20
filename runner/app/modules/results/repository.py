from sqlalchemy import select
from app.database.repository import BaseRepository
from app.modules.registrations.models import Registration
from app.modules.results.models import Result

class ResultRepository(BaseRepository[Result]):

    async def get_by_event(self, event_id: int):
        query = select(Result).where(Result.event_id == event_id).order_by(Result.absolute_place)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def get_by_registration(self, registration_id: int):
        query = select(Result).where(Result.registration_id == registration_id)
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

    async def get_event_results_for_rank(self, event_id: int):
        query = select(Result).where(Result.event_id == event_id).order_by(Result.finish_time)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def get_by_user(self, user_id: int) -> list[Result]:
        result = await self.session.execute(
            select(Result)
            .join(Result.registration)
            .where(Registration.user_id == user_id)
            .order_by(Result.created_at.desc())
        )
        return list(result.scalars().all())