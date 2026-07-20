from app.modules.users.repository import UserRepository
from app.modules.users.models import User
from app.modules.users.schemas import UserCreate
from app.core.security import hash_password, verify_password
from app.core.exceptions import AlreadyExistsError, InvalidCredentialsError


class UserService:
    def __init__(self, repository: UserRepository):
        self.repository = repository

    async def register(self, data: UserCreate) -> User:
        existing = await self.repository.get_by_email(data.email)
        if existing:
            raise AlreadyExistsError("Пользователь уже зарегистрирован")
        user = User(
            email=data.email,
            hashed_password=hash_password(data.password),
            full_name=data.full_name,
            birth_date=data.birth_date,
            gender=data.gender,
        )
        return await self.repository.create(user)

    async def authenticate(self, email: str, password: str) -> User:
        user = await self.repository.get_by_email(email)
        if not user or not verify_password(password, user.hashed_password):
            raise InvalidCredentialsError('неверные данные')
        return user

