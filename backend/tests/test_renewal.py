from datetime import datetime, timedelta, timezone
from unittest.mock import AsyncMock
from urllib.parse import parse_qs

import httpx
import pytest
from cryptography.fernet import Fernet
from fastapi import HTTPException

from app.auth.crypto import TokenCipher
from app.auth.renewal import access_token
from app.config import Settings
from app.db.models import User


@pytest.mark.parametrize("case", ["rotate", "peer", "expired", "rejected", "outage", "partial"])
async def test_renewal(case: str, monkeypatch: pytest.MonkeyPatch) -> None:
    now = datetime.now(timezone.utc)
    key = Fernet.generate_key().decode()
    cipher = TokenCipher(key)
    settings = Settings(
        _env_file=None, token_encryption_key=key,
        github_app_client_id="sample", github_app_client_secret="example",
    )
    user = User(
        access_token_enc=cipher.encrypt("old"), refresh_token_enc=cipher.encrypt("refresh"),
        access_token_expires_at=now + timedelta(minutes=4),
        refresh_token_expires_at=now + timedelta(days=-1 if case == "expired" else 1),
        needs_reauth=False,
    )
    db = AsyncMock()

    def reload(row: User, *, with_for_update: bool) -> None:
        assert with_for_update
        if case == "peer":
            row.access_token_enc = cipher.encrypt("new")
            row.refresh_token_enc = cipher.encrypt("rotated")
            row.access_token_expires_at = now + timedelta(hours=8)

    db.refresh.side_effect = reload
    calls = []

    def respond(request: httpx.Request) -> httpx.Response:
        calls.append(request)
        assert not request.url.query
        data = parse_qs(request.content.decode())
        assert data["grant_type"] == ["refresh_token"]
        assert data["refresh_token"] == ["refresh"]
        if case == "rejected":
            return httpx.Response(200, json={"error": "bad_refresh_token"})
        if case == "outage":
            return httpx.Response(503, text="Unavailable")
        if case == "partial":
            return httpx.Response(200, json={"access_token": "new"})
        return httpx.Response(200, json={
            "access_token": "new", "refresh_token": "rotated",
            "expires_in": 28800, "refresh_token_expires_in": 15897600,
        })

    client = httpx.AsyncClient(transport=httpx.MockTransport(respond))
    monkeypatch.setattr(httpx, "AsyncClient", lambda **kwargs: client)
    if case in ("rotate", "peer"):
        assert await access_token(user, db, settings) == "new"
        assert cipher.decrypt(user.refresh_token_enc) == "rotated"
        assert await access_token(user, db, settings) == "new"
        db.commit.assert_awaited_once()
    else:
        with pytest.raises(HTTPException) as error:
            await access_token(user, db, settings)
        permanent = case in ("expired", "rejected")
        assert error.value.status_code == (401 if permanent else 502)
        assert user.needs_reauth is permanent
        assert cipher.decrypt(user.access_token_enc) == "old"
        assert db.commit.await_count == int(permanent)
        assert db.rollback.await_count == int(not permanent)
    db.refresh.assert_awaited_once()
    assert len(calls) == (0 if case in ("peer", "expired") else 1)
    await client.aclose()
