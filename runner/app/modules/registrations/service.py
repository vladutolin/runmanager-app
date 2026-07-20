from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from app.modules.registrations.repository import RegistrationRepository
from app.modules.registrations.models import Registration, RegistrationStatus
from app.modules.events.repository import EventRepository
from app.modules.events.models import EventStatus, Event
from app.modules.users.models import User
from app.core.exceptions import (
    BadRequestError,
    NotFoundError,
    AlreadyExistsError,
    ForbiddenError,
)


class RegistrationService:
    def __init__(self,
                 registration_repo: RegistrationRepository,
                 event_repo: EventRepository):
        self.registration_repo = registration_repo
        self.event_repo = event_repo

    async def register(self, event_id: int, user: User) -> Registration:
        event = await self.event_repo.get_by_id(event_id)
        if not event:
            raise NotFoundError("Забег не найден")

        if event.status != EventStatus.PUBLISHED:
            raise BadRequestError("Регистрация недоступна")

        existing = await self.registration_repo.get_by_user_and_event(user_id=user.id, event_id=event_id)
        if existing:
            raise AlreadyExistsError("Вы уже зарегистрирорваны")

        registration = await self._register_with_lock(event_id, user.id)
        return registration

    async def _register_with_lock(self, event_id: int, user_id: int):
        async with self.registration_repo.session.begin_nested():
            query = (
                select(Event)
                .where(Event.id == event_id)
                .with_for_update()
            )
            result = await self.registration_repo.session.execute(query)
            event = result.scalar_one()

            confirmed_count = await self.registration_repo.count_confirmed(event_id)

            if confirmed_count >= event.max_runners:
                raise BadRequestError("Все места уже заняты")

            registration = Registration(
                user_id=user_id,
                event_id=event_id,
                status=RegistrationStatus.PENDING
            )
            try:
                self.registration_repo.session.add(registration)
                await self.registration_repo.session.flush()
            except IntegrityError:
                raise AlreadyExistsError("Вы уже зарегистрированы")

            await self.registration_repo.session.commit()
        await self.registration_repo.session.refresh(registration)
        return registration

    async def confirm(self, registration_id: int, organizer: User):
        registration = await self.registration_repo.get_by_id(registration_id)
        if not registration:
            raise NotFoundError("Регистрация не найдена")

        if registration.event.organizer_id != organizer.id:
            raise ForbiddenError('Вы не организатор')

        if registration.status != RegistrationStatus.PENDING:
            raise BadRequestError('Данную заявку нельзя подтвердить')

        bib_number = await self.registration_repo.get_next_bib_number(registration.event_id)

        registration.status = RegistrationStatus.CONFIRMED
        registration.bib_number = bib_number

        await self.registration_repo.session.commit()
        await self.registration_repo.session.refresh(registration)

        from app.tasks.email_tasks import send_registration_confirmation
        send_registration_confirmation.delay(
            email=registration.user.email,
            name=registration.user.full_name,
            event_title=registration.event.title,
            bib_number=bib_number,
        )

        return registration

    async def cancel(self, registration_id: int, user: User):
        registration = await self.registration_repo.get_by_id(registration_id)
        if not registration:
            raise NotFoundError('Данной регистрации не существует')

        if registration.user_id != user.id:
            raise ForbiddenError('Это не ваша заявка')

        if registration.status == RegistrationStatus.CANCELLED:
            raise BadRequestError('Заявка уже отменена')

        registration.status = RegistrationStatus.CANCELLED
        await self.registration_repo.session.commit()
        await self.registration_repo.session.refresh(registration)
        return registration