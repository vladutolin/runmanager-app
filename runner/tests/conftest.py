import pytest
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from app.main import app
from app.database.base import Base
from app.dependencies import get_db
from app.modules.users.models import User, UserRole
from app.core.security import hash_password, create_access_token

TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

engine_test = create_async_engine(TEST_DATABASE_URL, echo=False)

AsyncSessionTest = async_sessionmaker(
    engine_test, class_=AsyncSession, expire_on_commit=False,
)


@pytest.fixture(scope="session", autouse=True)
async def setup_database():
    async with engine_test.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with engine_test.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture(autouse=True)
async def clean_tables():
    yield
    async with engine_test.begin() as conn:
        for table in reversed(Base.metadata.sorted_tables):
            await conn.execute(table.delete())


@pytest.fixture
async def db_session():

    async with AsyncSessionTest() as session:
        yield session


@pytest.fixture
async def client():
    async def override_get_db():
        async with AsyncSessionTest() as session:
            try:
                yield session
            except Exception:
                await session.rollback()
                raise

    app.dependency_overrides[get_db] = override_get_db

    async with AsyncClient(transport=ASGITransport(app=app),
                           base_url="http://test") as ac:
        yield ac

    app.dependency_overrides.clear()


@pytest.fixture
async def athlete_user(db_session: AsyncSession) -> User:
    user = User(
        email="athlete@test.com",
        hashed_password=hash_password("password123"),
        full_name="Иван Бегунов",
        role=UserRole.ATHLETE,
        is_active=True,
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user


@pytest.fixture
async def organizer_user(db_session: AsyncSession) -> User:
    user = User(
        email="organizer@test.com",
        hashed_password=hash_password("password123"),
        full_name="Пётр Организаторов",
        role=UserRole.ORGANIZER,
        is_active=True,
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user


@pytest.fixture
async def athlete_token(athlete_user: User) -> str:
    return create_access_token(data={"sub": athlete_user.email})


@pytest.fixture
async def organizer_token(organizer_user: User) -> str:
    return create_access_token(data={"sub": organizer_user.email})


@pytest.fixture
def auth_headers_athlete(athlete_token: str) -> dict:
    return {"Authorization": f"Bearer {athlete_token}"}


@pytest.fixture
def auth_headers_organizer(organizer_token: str) -> dict:
    return {"Authorization": f"Bearer {organizer_token}"}