from typing import AsyncGenerator, Annotated
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.session import AsyncSessionLocal
from app.modules.users.repository import UserRepository
from app.modules.users.service import UserService
from app.modules.users.models import User
from app.modules.events.models import Event
from app.modules.events.repository import EventRepository
from app.modules.events.service import EventService
from app.cache.redis_client import get_redis
from app.cache.cache import CacheService
from redis.asyncio import Redis


async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise


async def get_cache(redis: Annotated[Redis, Depends(get_redis)]) -> CacheService:
    return CacheService(redis)


def get_user_repository(session: Annotated[AsyncSession, Depends(get_db)]) -> UserRepository:
    return UserRepository(User, session)


def get_user_service(repository: Annotated[UserRepository, Depends(get_user_repository)]) -> UserService:
    return UserService(repository)


def get_event_repository(session: Annotated[AsyncSession, Depends(get_db)]):
    return EventRepository(Event, session)


def get_event_service(repository: Annotated[EventRepository, Depends(get_event_repository)]):
    return EventService(repository)

