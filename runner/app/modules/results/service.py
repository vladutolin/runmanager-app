from datetime import timedelta, date
from app.modules.results.repository import ResultRepository
from app.modules.results.models import Result, AgeCategory
from app.modules.results.schemas import ResultCreate, ResultResponse
from app.modules.events.repository import EventRepository
from app.modules.events.models import EventStatus
from app.modules.registrations.repository import RegistrationRepository
from app.modules.registrations.models import RegistrationStatus
from app.cache.cache import CacheService
from app.modules.users.models import User
from app.core.exceptions import (
    NotFoundError,
    BadRequestError,
    ForbiddenError,
    AlreadyExistsError,
)
from app.rabbitmq import publish_event


def get_age_category(birth_date: date) -> AgeCategory:
    today = date.today()
    age = today.year - birth_date.year - (
        (today.month, today.day) < (birth_date.month, birth_date.day)
    )

    if age < 18:
        return AgeCategory.U18
    elif age < 40:
        return AgeCategory.A18_39
    elif age < 50:
        return AgeCategory.A40_49
    elif age < 60:
        return AgeCategory.A50_59
    else:
        return AgeCategory.A60_PLUS


class ResultService:
    def __init__(self,
                result_repo: ResultRepository,
                event_repo: EventRepository,
                registration_repo: RegistrationRepository,
                cache: CacheService,):
        self.result_repo = result_repo
        self.event_repo = event_repo
        self.registration_repo = registration_repo
        self.cache = cache

    async def add_result(self, event_id: int, registration_id: int, finish_time: timedelta, organizer: User):
        event = await self.event_repo.get_by_id(event_id)
        if not event:
            raise NotFoundError('Забег не найден')

        if event.organizer_id != organizer.id:
            raise ForbiddenError("Вы не организатор забега")

        if event.status != EventStatus.FINISHED:
            raise BadRequestError("забег ещё не завершен")

        registration = await self.registration_repo.get_by_id(registration_id)
        if not registration:
            raise NotFoundError(f"Регистрация #{registration_id} не найдена")

        if registration.event_id != event_id:
            raise BadRequestError(
                "Регистрация не принадлежит этому забегу"
            )

        if registration.status != RegistrationStatus.CONFIRMED:
            raise BadRequestError(
                "Результат можно внести только подтверждённому участнику"
            )

        existing = await self.result_repo.get_by_registration(registration_id)
        if existing:
            raise AlreadyExistsError("Результат для этого участника уже внесён")

        user = registration.user
        age_category = None
        if user.birth_date:
            age_category = get_age_category(user.birth_date)

        result = Result(
            registration_id=registration_id,
            event_id=event_id,
            finish_time=finish_time,
            age_category=age_category,
        )
        await self.cache.delete(f"event:{event_id}:results")
        return await self.result_repo.create(result)

    async def calculate_places(self, event_id: int, organizer: User):
        event = await self.event_repo.get_by_id(event_id)
        if not event:
            raise NotFoundError("Забег не найден")

        if event.organizer_id != organizer.id:
            raise ForbiddenError("Вы не организатор забега")

        results = await self.result_repo.get_event_results_for_rank(event_id)
        if not results:
            raise BadRequestError("Нет результатов по данному забегу")

        for place, result in enumerate(results, start=1):
            result.absolute_place = place

        category_groups: dict[int, list[Result]] = {}
        for result in results:
            user = result.registration.user
            if result.age_category:
                key = result.age_category
                if key not in category_groups:
                    category_groups[key] = []
                category_groups[key].append(result)

        for group_results in category_groups.values():
            for place, result in enumerate(group_results, start=1):
                result.category_place = place

        await self.result_repo.session.commit()
        results = await self.result_repo.get_by_event(event_id)

        await self.cache.delete(f"event:{event_id}:results")

        # Готовим данные для задачи — только простые типы
        results_data = [
            {
                "email": r.registration.user.email,
                "name": r.registration.user.full_name,
                "finish_time": str(r.finish_time),
                "absolute_place": r.absolute_place,
            }
            for r in results
        ]

        # Кладём задачу в очередь и сразу идём дальше
        from app.tasks.notification_tasks import notify_results_published
        notify_results_published.delay(
            event_id=event_id,
            event_title=event.title,
            results=results_data,
        )

        payload = {
            "event_id": event_id,
            "event_title": results[0].registration.event.title,
            "event_date": str(results[0].registration.event.event_date.date()),
            "location": results[0].registration.event.location,
            "distance": str(results[0].registration.event.distance),
            "participants": [
                {
                    "name": r.registration.user.full_name,
                    "email": r.registration.user.email,
                    "bib_number": r.registration.bib_number,
                    "finish_time": str(r.finish_time),
                    "absolute_place": r.absolute_place,
                    "category_place": r.category_place,
                    "age_category": r.age_category.value if r.age_category else None,
                }
                for r in results
            ],
        }
        await publish_event("results.published", payload)
        return results

    async def get_event_results(self, event_id: int) -> list[ResultResponse]:
        event = await self.event_repo.get_by_id(event_id)
        if not event:
            raise NotFoundError(f"Забег #{event_id} не найден")

        cache_key = f"event:{event_id}:results"

        cached = await self.cache.get(cache_key)
        if cached is not None:
            return [ResultResponse.model_validate(item) for item in cached]

        results = await self.result_repo.get_by_event(event_id)

        results_data = [
            ResultResponse.model_validate(r) for r in results
        ]

        await self.cache.set(cache_key, [r.model_dump(mode="json") for r in results_data], expire_seconds=3600)
        return results_data
























