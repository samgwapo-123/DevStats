"""Account-scoped history and permanent DevStats account removal."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.sessions import SessionStore
from app.config import Settings, get_settings
from app.db.models import User
from app.db.session import get_db_session
from app.github.client import GitHubClient
from app.routers.auth import SESSION_COOKIE, get_current_user, redis_dependency
from app.routers.me import get_github_client
from app.services.history import Observation, capture, history

router = APIRouter(prefix="/api/me", tags=["account"])
Account = Annotated[User, Depends(get_current_user)]
Database = Annotated[AsyncSession, Depends(get_db_session)]
Cache = Annotated[Redis, Depends(redis_dependency)]
Client = Annotated[GitHubClient, Depends(get_github_client)]


@router.get("/snapshots")
async def snapshots(user: Account, db: Database, response: Response) -> list[Observation]:
    response.headers["Cache-Control"] = "private, no-store"
    return await history(db, user.id)


@router.post("/snapshots", status_code=204)
async def record(user: Account, db: Database, client: Client, cache: Cache) -> Response:
    await capture(user, db, client, cache)
    return Response(status_code=204)


class Confirmation(BaseModel):
    login: str


@router.delete("/account", status_code=204)
async def delete_account(
    request: Request, confirmation: Confirmation, user: Account, db: Database,
    cache: Cache, settings: Annotated[Settings, Depends(get_settings)],
) -> Response:
    if request.headers.get("origin") != settings.frontend_url.rstrip("/"):
        raise HTTPException(403, "Delete your account from the DevStats dashboard.")
    if confirmation.login != user.login:
        raise HTTPException(400, "Enter your exact GitHub username to confirm.")
    # Include earlier login caches. Never scan or remove another account's data.
    keys = [key async for key in cache.scan_iter(match=f"me:{user.id}:*", count=100)]
    if keys:
        await cache.delete(*keys)
    await db.delete(user)
    await db.commit()
    # Other devices' sessions can no longer resolve a user and expire automatically.
    await SessionStore(cache).delete_session(request.cookies[SESSION_COOKIE])
    response = Response(status_code=204)
    response.delete_cookie(SESSION_COOKIE, path="/", httponly=True, samesite="lax")
    return response
