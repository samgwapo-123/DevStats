"""GitHub App login, callback, logout, and current-user routes."""

from collections.abc import AsyncIterator
from datetime import datetime, timedelta, timezone
from typing import Annotated
from secrets import compare_digest

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from fastapi.responses import RedirectResponse
from redis.asyncio import Redis
from redis.exceptions import RedisError
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.crypto import TokenCipher
from app.auth.github_oauth import GitHubOAuthError, authorization_url, exchange_code, fetch_user
from app.auth.sessions import OAUTH_STATE_TTL_SECONDS, SESSION_TTL_SECONDS, SessionStore
from app.config import Settings, get_settings
from app.db.models import User
from app.db.session import get_db_session

router = APIRouter(prefix="/api/auth", tags=["auth"])
me_router = APIRouter(prefix="/api/me", tags=["account"])
SESSION_COOKIE = "dp_session"


def get_redis(settings: Annotated[Settings, Depends(get_settings)]) -> Redis:
    """Create a Redis client for one request; route dependencies close it afterward."""
    if not settings.redis_url:
        raise HTTPException(status_code=503, detail="Session storage is not configured")
    return Redis.from_url(settings.redis_url, socket_connect_timeout=5, socket_timeout=5)


async def redis_dependency(client: Annotated[Redis, Depends(get_redis)]) -> AsyncIterator[Redis]:
    try:
        yield client
    except RedisError:
        raise HTTPException(status_code=503, detail="Session storage is unavailable") from None
    finally:
        await client.aclose()


@router.get("/login")
async def login(
    settings: Annotated[Settings, Depends(get_settings)],
    redis: Annotated[Redis, Depends(redis_dependency)],
) -> RedirectResponse:
    """Start GitHub authorization after storing a single-use CSRF state."""
    if not settings.github_app_client_id:
        raise HTTPException(status_code=503, detail="GitHub App is not configured")
    state = await SessionStore(redis).create_oauth_state()
    response = RedirectResponse(
        authorization_url(settings.github_app_client_id, state, settings.oauth_redirect_uri),
        status_code=302,
    )
    response.set_cookie(
        "dp_oauth", state, max_age=OAUTH_STATE_TTL_SECONDS, path="/api/auth",
        secure=settings.env.lower() == "production", httponly=True, samesite="lax",
    )
    return response


@router.get("/callback")
async def callback(
    request: Request,
    settings: Annotated[Settings, Depends(get_settings)],
    redis: Annotated[Redis, Depends(redis_dependency)],
    session: Annotated[AsyncSession, Depends(get_db_session)],
    code: str | None = None,
    state: str | None = None,
    error: str | None = None,
) -> RedirectResponse:
    """Validate OAuth state, exchange the code, save encrypted credentials, and sign in."""
    # Installation can return without a login attempt. Start a fresh browser-bound flow.
    if not state and request.query_params.get("installation_id") and not error:
        return RedirectResponse("/api/auth/login", status_code=302)
    browser_state = request.cookies.get("dp_oauth", "")
    if (
        not state or not compare_digest(state.encode(), browser_state.encode())
        or not await SessionStore(redis).consume_oauth_state(state)
    ):
        raise HTTPException(status_code=400, detail="Invalid or expired OAuth state")
    if error or not code:
        raise HTTPException(status_code=400, detail="GitHub authorization was not completed")
    if not settings.github_app_client_id or not settings.github_app_client_secret:
        raise HTTPException(status_code=503, detail="GitHub App credentials are not configured")
    if not settings.token_encryption_key:
        raise HTTPException(status_code=503, detail="Token encryption is not configured")

    try:
        tokens = await exchange_code(
            code,
            client_id=settings.github_app_client_id,
            client_secret=settings.github_app_client_secret,
            redirect_uri=settings.oauth_redirect_uri,
        )
        access_token = str(tokens["access_token"])
        profile = await fetch_user(access_token)
    except GitHubOAuthError as exc:
        raise HTTPException(status_code=502, detail="GitHub authorization failed") from exc

    user = await session.scalar(select(User).where(User.github_id == int(profile["id"])))
    if user is None:
        user = User(github_id=int(profile["id"]), login=str(profile["login"]))
        session.add(user)

    now = datetime.now(timezone.utc)
    user.login = str(profile["login"])
    user.name = str(profile["name"]) if profile.get("name") is not None else None
    user.avatar_url = str(profile["avatar_url"]) if profile.get("avatar_url") else None
    cipher = TokenCipher(settings.token_encryption_key)
    user.access_token_enc = cipher.encrypt(access_token)
    access_expires = tokens.get("expires_in")
    user.access_token_expires_at = (
        now + timedelta(seconds=int(access_expires)) if access_expires is not None else None
    )
    refresh_token = tokens.get("refresh_token")
    user.refresh_token_enc = cipher.encrypt(str(refresh_token)) if refresh_token else None
    refresh_expires = tokens.get("refresh_token_expires_in")
    user.refresh_token_expires_at = (
        now + timedelta(seconds=int(refresh_expires)) if refresh_expires is not None else None
    )
    user.needs_reauth = False
    user.last_login_at = now
    await session.commit()
    await session.refresh(user)

    store = SessionStore(redis)
    if previous := request.cookies.get(SESSION_COOKIE):
        await store.delete_session(previous)
    session_id = await store.create_session(user.id)
    response = RedirectResponse(f"{settings.frontend_url.rstrip('/')}/dashboard", status_code=302)
    response.delete_cookie("dp_oauth", path="/api/auth")
    response.set_cookie(
        SESSION_COOKIE,
        session_id,
        max_age=SESSION_TTL_SECONDS,
        httponly=True,
        secure=settings.env.lower() == "production",
        samesite="lax",
        path="/",
    )
    return response


@router.post("/logout", status_code=204)
async def logout(
    request: Request,
    redis: Annotated[Redis, Depends(redis_dependency)],
) -> Response:
    """Delete the server session and clear its browser cookie."""
    session_id = request.cookies.get(SESSION_COOKIE)
    if session_id:
        await SessionStore(redis).delete_session(session_id)
    response = Response(status_code=204)
    response.delete_cookie(SESSION_COOKIE, path="/", httponly=True, samesite="lax")
    return response


async def get_current_user(
    request: Request,
    redis: Annotated[Redis, Depends(redis_dependency)],
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> User:
    """Resolve the HttpOnly session cookie to its database user."""
    session_id = request.cookies.get(SESSION_COOKIE)
    user_id = await SessionStore(redis).get_user_id(session_id) if session_id else None
    if user_id is None:
        raise HTTPException(status_code=401, detail="Authentication required")
    user = await session.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=401, detail="Authentication required")
    return user


@me_router.get("")
async def current_user(user: Annotated[User, Depends(get_current_user)]) -> dict[str, object]:
    """Return safe account basics without exposing stored tokens."""
    return {
        "id": user.id,
        "github_id": user.github_id,
        "login": user.login,
        "name": user.name,
        "avatar_url": user.avatar_url,
        "needs_reauth": user.needs_reauth,
    }
