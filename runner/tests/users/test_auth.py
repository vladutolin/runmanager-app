import pytest
from httpx import AsyncClient


class TestRegister:

    async def test_register_success(self, client: AsyncClient):
        response = await client.post("/api/v1/auth/register", json={
            "email": "new@test.com",
            "password": "pwd1234",
            "full_name": "name name",
            "birth_date": "2026-07-13",
            "gender": "string",
        })
        assert response.status_code == 201
        data = response.json()
        assert data["email"] == "new@test.com"
        assert data["full_name"] == "name name"
        assert "hashed_password" not in data


    async def test_register_duplicate_email(self, client: AsyncClient):
        payload = {
            "email": "duplicate@test.com",
            "password": "password123",
            "full_name": "Тест",
            "birth_date": "2026-07-13",
            "gender": "string",
        }
        await client.post("/api/v1/auth/register", json=payload)
        response = await client.post("/api/v1/auth/register", json=payload)

        assert response.status_code == 409


    async def test_register_invalid_email(self, client: AsyncClient):
        response = await client.post("/api/v1/auth/register", json={
            "email": "not-an-email",
            "password": "password123",
            "full_name": "Тест",
        })
        assert response.status_code == 422


class TestLogin:

    async def test_login_success(self, client: AsyncClient, athlete_user):
        response = await client.post(
            "/api/v1/auth/login",
            data={  # form-data, не json
                "username": "athlete@test.com",
                "password": "password123",
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"

    async def test_login_wrong_password(self, client: AsyncClient, athlete_user):
        response = await client.post(
            "/api/v1/auth/login",
            data={
                "username": "athlete@test.com",
                "password": "wrongpassword",
            },
        )
        assert response.status_code == 401

    async def test_login_nonexistent_user(self, client: AsyncClient):
        response = await client.post(
            "/api/v1/auth/login",
            data={
                "username": "ghost@test.com",
                "password": "password123",
            },
        )
        assert response.status_code == 401


class TestMe:

    async def test_get_me_success(
        self, client: AsyncClient, athlete_user, auth_headers_athlete
    ):
        response = await client.get(
            "/api/v1/auth/me",
            headers=auth_headers_athlete,
        )
        assert response.status_code == 200
        assert response.json()["email"] == athlete_user.email

    async def test_get_me_unauthorized(self, client: AsyncClient):
        response = await client.get("/api/v1/auth/me")
        assert response.status_code == 401

    async def test_get_me_invalid_token(self, client: AsyncClient):
        response = await client.get(
            "/api/v1/auth/me",
            headers={"Authorization": "Bearer invalid.token.here"},
        )
        assert response.status_code == 401