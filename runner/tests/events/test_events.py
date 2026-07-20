import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from app.modules.events.models import Event, EventStatus
from datetime import datetime, timezone, timedelta


def event_payload(**kwargs):
    defaults = {
        "title": "Тестовый забег",
        "description": "Описание",
        "event_date": (
            datetime.now(timezone.utc) + timedelta(days=30)
        ).isoformat(),
        "location": "Москва, Парк Горького",
        "distance": "10.00",
        "max_runners": 100,
    }
    defaults.update(kwargs)
    return defaults


class TestCreateEvent:

    async def test_orginizer_can_create(self, client: AsyncClient, auth_headers_organizer):
        response = await client.post(
            "api/v1/events",
            json=event_payload(),
            headers=auth_headers_organizer,
        )
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "Тестовый забег"
        assert data["status"] == "draft"

    async def test_athlete_cannot_create(
        self, client: AsyncClient, auth_headers_athlete
    ):
        response = await client.post(
            "/api/v1/events",
            json=event_payload(),
            headers=auth_headers_athlete,
        )
        assert response.status_code == 403

    async def test_unauthorized_cannot_create(self, client: AsyncClient):
        response = await client.post("/api/v1/events", json=event_payload())
        assert response.status_code == 401


class TestPublishEvent:

    async def test_publish_draft(
        self,
        client: AsyncClient,
        auth_headers_organizer,
    ):
        # Создаём
        create_response = await client.post(
            "/api/v1/events",
            json=event_payload(),
            headers=auth_headers_organizer,
        )
        event_id = create_response.json()["id"]

        # Публикуем
        response = await client.post(
            f"/api/v1/events/{event_id}/publish",
            headers=auth_headers_organizer,
        )
        assert response.status_code == 200
        assert response.json()["status"] == "published"

    async def test_cannot_publish_twice(
        self,
        client: AsyncClient,
        auth_headers_organizer,
    ):
        create_response = await client.post(
            "/api/v1/events",
            json=event_payload(),
            headers=auth_headers_organizer,
        )
        event_id = create_response.json()["id"]

        await client.post(
            f"/api/v1/events/{event_id}/publish",
            headers=auth_headers_organizer,
        )
        response = await client.post(
            f"/api/v1/events/{event_id}/publish",
            headers=auth_headers_organizer,
        )
        assert response.status_code == 400
