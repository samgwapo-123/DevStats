import json
from pathlib import Path
from unittest.mock import AsyncMock, Mock

import httpx
import pytest
from cryptography.fernet import Fernet

from app.auth.crypto import TokenCipher
from app.config import Settings, get_settings
from app.db.models import User
from app.db.session import get_db_session
from app.github.client import GitHubAPIError, GitHubClient, RateLimit
from app.main import app
from app.routers import auth

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.mark.asyncio
async def test_dashboard_session(monkeypatch: pytest.MonkeyPatch) -> None:
    settings = Settings(
        _env_file=None, env="production", github_app_client_id="sample",
        github_app_client_secret="example", token_encryption_key=Fernet.generate_key().decode(),
    )
    cache = {}
    redis = AsyncMock()
    def store(key: str, value: str, ex: int, nx: bool = False) -> bool:
        if nx and key in cache:
            return False
        cache[key] = value
        return True

    redis.set.side_effect = store
    redis.ttl.return_value = 42
    redis.get.side_effect = cache.get
    redis.delete.side_effect = lambda *keys: sum(cache.pop(k, None) is not None for k in keys)
    user = User(id=1, github_id=42, login="old")
    db = AsyncMock()
    db.scalar.return_value = db.get.return_value = user
    monkeypatch.setitem(app.dependency_overrides, get_settings, lambda: settings)
    monkeypatch.setitem(app.dependency_overrides, get_db_session, lambda: db)
    monkeypatch.setitem(app.dependency_overrides, auth.redis_dependency, lambda: redis)
    profile = json.loads((FIXTURES / "profile.json").read_text()) | {"id": 42}
    repos = json.loads((FIXTURES / "repos.json").read_text())
    for index, repo in enumerate(repos):
        repo.update(id=index, html_url="https://github.com/" + repo["full_name"],
                    visibility="private" if repo["private"] else "public")
    tokens = {"access_token": "sample-access", "refresh_token": "sample-refresh"}
    monkeypatch.setattr(auth, "exchange_code", AsyncMock(return_value=tokens))
    monkeypatch.setattr(auth, "fetch_user", AsyncMock(return_value=profile))
    github = AsyncMock(spec=GitHubClient)
    github.get.side_effect = [profile, {"installations": [
        {"account": {"id": 42}, "repository_selection": "selected"}
    ]}] * 2
    github.graphql.return_value = json.loads((FIXTURES / "contributions.json").read_text())
    github.get_paginated.return_value = repos
    github.get_repo_languages.return_value = {"Python": 12}
    monkeypatch.setattr("app.routers.me.GitHubClient", Mock(return_value=github))

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="https://test") as client:
        assert (await client.get("/api/me")).status_code == 401
        assert (await client.get("/api/me/contributions")).status_code == 401
        assert (await client.post("/api/me/refresh")).status_code == 401
        login = await client.get("/api/auth/login")
        state = httpx.URL(login.headers["location"]).params["state"]
        callback = f"/api/auth/callback?code=example&state={state}"
        async with httpx.AsyncClient(transport=transport, base_url="https://test") as other:
            assert (await other.get(callback)).status_code == 400
        response = await client.get(callback)
        assert response.status_code == 302
        assert "Secure" in response.headers["set-cookie"]
        assert "HttpOnly" in response.headers["set-cookie"]
        assert "oauth:state:" + state not in cache
        assert (await client.get(callback)).status_code == 400
        cipher = TokenCipher(settings.token_encryption_key)
        assert cipher.decrypt(user.access_token_enc) == tokens["access_token"]
        assert cipher.decrypt(user.refresh_token_enc) == tokens["refresh_token"]
        account = await client.get("/api/me")
        assert account.json()["login"] == profile["login"]
        assert "token" not in account.text
        summary = (await client.get("/api/me/summary")).json()
        assert summary["private_access"] == "partial"
        assert summary["totals"]["stars"] == 46
        assert (await client.get("/api/me/summary")).json()["cached"]
        assert len((await client.get("/api/me/repos")).json()) == 4
        languages = (await client.get("/api/me/languages")).json()
        assert languages["bytes"] == [{"language": "Python", "bytes": 36}]
        github.get_paginated.assert_awaited_once()
        calendar = (await client.get("/api/me/contributions")).json()
        assert calendar["total"] == 6 and calendar["restricted"] == 1
        assert calendar["monthly"] == {"2025-12": 2, "2026-01": 4}
        assert (await client.get("/api/me/contributions")).json()["cached"]
        github.graphql.assert_awaited_once()
        cache["me:2:other:contrib"] = "untouched"
        fresh = await client.post("/api/me/refresh")
        assert fresh.status_code == 200
        assert not fresh.json()["contributions"]["cached"]
        assert not fresh.json()["summary"]["cached"]
        assert cache["me:2:other:contrib"] == "untouched"
        limited = await client.post("/api/me/refresh")
        assert limited.status_code == 429 and limited.headers["retry-after"] == "42"
        assert github.graphql.await_count == github.get_paginated.await_count == 2
        github.get.side_effect = GitHubAPIError(401, "Revoked", RateLimit(None, None))
        cache.pop(next(key for key in cache if key.endswith(":summary")))
        rejected = await client.get("/api/me/summary")
        assert rejected.status_code == 401
        assert rejected.json()["detail"]["code"] == "reauth_required"
        assert user.needs_reauth
        assert (await client.get("/api/me/repos")).status_code == 401
        assert (await client.post("/api/auth/logout")).status_code == 204
        assert not any(key.startswith("session:") for key in cache)
        assert (await client.get("/api/me/summary")).status_code == 401
