"""Coordinate GitHub App credential rotation across API workers."""

from datetime import datetime, timedelta, timezone

from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.crypto import TokenCipher
from app.auth.github_oauth import GitHubOAuthError, RefreshRejected, refresh_tokens
from app.config import Settings
from app.db.models import User


def reconnect() -> HTTPException:
    return HTTPException(401, {"code": "reauth_required", "message": "Reconnect GitHub."})


def due(user: User) -> bool:
    expiry = user.access_token_expires_at
    return expiry is not None and expiry <= datetime.now(timezone.utc) + timedelta(minutes=5)


async def access_token(user: User, db: AsyncSession, settings: Settings) -> str:
    if user.needs_reauth or not user.access_token_enc:
        raise reconnect()
    if not settings.token_encryption_key:
        raise HTTPException(503, "Token encryption is not configured")
    cipher = TokenCipher(settings.token_encryption_key)
    if not due(user):
        return cipher.decrypt(user.access_token_enc)

    # The token is single-use. Re-read after acquiring the lock in case a peer rotated it.
    await db.refresh(user, with_for_update=True)
    if user.needs_reauth or not user.access_token_enc:
        raise reconnect()
    if not due(user):
        token = cipher.decrypt(user.access_token_enc)
        await db.commit()
        return token

    now = datetime.now(timezone.utc)
    try:
        if not user.refresh_token_enc or (
            user.refresh_token_expires_at and user.refresh_token_expires_at <= now
        ):
            raise RefreshRejected
        if not settings.github_app_client_id or not settings.github_app_client_secret:
            raise HTTPException(503, "GitHub App credentials are not configured")
        pair = await refresh_tokens(
            cipher.decrypt(user.refresh_token_enc),
            client_id=settings.github_app_client_id,
            client_secret=settings.github_app_client_secret,
        )
    except RefreshRejected:
        user.needs_reauth = True
        await db.commit()
        raise reconnect() from None
    except GitHubOAuthError:
        await db.rollback()
        raise HTTPException(502, {
            "code": "github_unavailable", "message": "GitHub is unavailable. Try again shortly."
        }) from None

    token = pair.access_token.get_secret_value()
    user.access_token_enc = cipher.encrypt(token)
    user.refresh_token_enc = cipher.encrypt(pair.refresh_token.get_secret_value())
    user.access_token_expires_at = now + timedelta(seconds=pair.expires_in)
    user.refresh_token_expires_at = now + timedelta(seconds=pair.refresh_token_expires_in)
    await db.commit()
    return token
