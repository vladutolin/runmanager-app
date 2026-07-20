from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database.repository import BaseRepository
from app.modules.users.models import User


class UserRepository(BaseRepository[User]):

    async def get_by_email(self, email: str) -> User | None:
        query = select(User).where(User.email == email)
        result = await self.session.execute(query)
        return result.scalar_one_or_none()
