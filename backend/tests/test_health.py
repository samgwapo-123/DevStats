import httpx
import pytest

from app.main import app


@pytest.mark.asyncio
async def test_health_reports_api_available_without_external_credentials() -> None:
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
