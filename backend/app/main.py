"""FastAPI entry point for DevStats."""

from fastapi import FastAPI

from app.config import get_settings
from app.db.health import check_database_connection

app = FastAPI(title="DevStats API", version="0.1.0")


@app.get("/api/health", tags=["system"])
async def health() -> dict[str, object]:
    """Report API and configured dependency connectivity without leaking secrets."""
    settings = get_settings()
    database = "not_configured"
    if settings.database_url:
        database = "ok" if await check_database_connection(settings.database_url) else "unavailable"
    redis = "not_configured" if not settings.redis_url else "not_checked"
    return {
        "status": "degraded" if "unavailable" in (database, redis) else "ok",
        "environment": settings.env,
        "dependencies": {
            "database": database,
            "redis": redis,
        },
        "github_public_rate_limit_remaining": None,
    }
