"""FastAPI entry point for DevStats."""

from fastapi import FastAPI

from app.config import get_settings

app = FastAPI(title="DevStats API", version="0.1.0")


@app.get("/api/health", tags=["system"])
async def health() -> dict[str, object]:
    """Report API availability and which optional integrations are configured."""
    settings = get_settings()
    return {
        "status": "ok",
        "environment": settings.env,
        "dependencies": {
            "database": "not_configured" if not settings.database_url else "not_checked",
            "redis": "not_configured" if not settings.redis_url else "not_checked",
        },
        "github_public_rate_limit_remaining": None,
    }
