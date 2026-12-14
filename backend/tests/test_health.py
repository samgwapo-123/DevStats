import httpx
import pytest
from redis.exceptions import ConnectionError as RedisConnectionError

import app.main as main
from app.config import Settings, get_settings
from app.main import app
from app.routers.auth import get_redis


@pytest.mark.asyncio
async def test_login_fails_closed_when_session_store_is_down():
    class Offline:
        async def set(self, *args, **kwargs):
            raise RedisConnectionError("private connection details")

        async def aclose(self):
            pass

    app.dependency_overrides[get_redis] = Offline
    app.dependency_overrides[get_settings] = lambda: Settings(github_app_client_id="test")
    try:
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
            response = await client.get("/api/auth/login")
        assert response.status_code == 503
        assert "private" not in response.text
        assert "location" not in response.headers
    finally:
        del app.dependency_overrides[get_redis]
        del app.dependency_overrides[get_settings]


def test_upstash_uses_tls_without_changing_local_redis():
    assert Settings(redis_url="redis://default:test@demo.upstash.io:6379").redis_url == (
        "rediss://default:test@demo.upstash.io:6379"
    )
    assert Settings(redis_url="redis://localhost:6379").redis_url == "redis://localhost:6379"


@pytest.mark.asyncio
async def test_health_reports_unconfigured_services_without_external_credentials(monkeypatch) -> None:
    monkeypatch.setattr(
        main,
        "get_settings",
        lambda: Settings(env="test", database_url=None, redis_url=None),
    )
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app),
        base_url="http://test",
    ) as client:
        response = await client.get("/api/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert response.json()["dependencies"] == {
        "database": "not_configured",
        "redis": "not_configured",
    }


@pytest.mark.asyncio
async def test_health_marks_database_unavailable_without_leaking_connection_details(monkeypatch) -> None:
    async def unavailable(_: str) -> bool:
        return False

    monkeypatch.setattr(
        main,
        "get_settings",
        lambda: Settings(
            env="test", redis_url=None, database_url="postgresql+asyncpg://example.invalid/db"
        ),
    )
    monkeypatch.setattr(main, "check_database_connection", unavailable)
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app),
        base_url="http://test",
    ) as client:
        response = await client.get("/api/health")

    assert response.json()["status"] == "degraded"
    assert response.json()["dependencies"]["database"] == "unavailable"
    assert "postgresql" not in response.text


@pytest.mark.asyncio
async def test_health_marks_redis_unavailable_without_leaking_connection_details(monkeypatch) -> None:
    async def unavailable(_: str) -> bool:
        return False

    monkeypatch.setattr(
        main,
        "get_settings",
        lambda: Settings(env="test", database_url=None, redis_url="rediss://default:secret@example"),
    )
    monkeypatch.setattr(main, "check_redis_connection", unavailable)
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app),
        base_url="http://test",
    ) as client:
        response = await client.get("/api/health")

    assert response.json()["status"] == "degraded"
    assert response.json()["dependencies"]["redis"] == "unavailable"
    assert "rediss" not in response.text
