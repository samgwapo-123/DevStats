"""FastAPI entry point for DevStats."""

from fastapi import FastAPI

from app.cache import check_redis_connection
from app.config import get_settings
from app.db.health import check_database_connection
from app.routers.account import router as account_router
from app.routers.auth import me_router, router as auth_router
from app.routers.me import router as me_data_router
from app.routers.public import router as public_router

app = FastAPI(title="DevStats API", version="0.1.0")
app.include_router(auth_router)
app.include_router(me_router)
app.include_router(me_data_router)
app.include_router(account_router)
app.include_router(public_router)


@app.get("/api/health", tags=["system"])
async def health() -> dict[str, object]:
    """Report API and configured dependency connectivity without leaking secrets."""
    settings = get_settings()
    database = "not_configured"
    if settings.database_url:
        database = "ok" if await check_database_connection(settings.database_url) else "unavailable"
    redis = "not_configured"
    if settings.redis_url:
        redis = "ok" if await check_redis_connection(settings.redis_url) else "unavailable"
    return {
        "status": "degraded" if "unavailable" in (database, redis) else "ok",
        "environment": settings.env,
        "dependencies": {
            "database": database,
            "redis": redis,
        },
        "github_public_rate_limit_remaining": None,
    }
