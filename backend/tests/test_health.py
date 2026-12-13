import httpx
import pytest

import app.main as main
from app.config import Settings
from app.main import app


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
