from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import httpx
import pytest
from sqlalchemy.dialects.postgresql import dialect

from app.config import Settings, get_settings
from app.db.models import User
from app.db.session import get_db_session
from app.jobs import snapshots
from app.main import app
from app.routers.auth import redis_dependency
from app.routers.me import get_github_client
from app.services import history

NOW = datetime.now(timezone.utc)


def dashboard():
    return SimpleNamespace(
        summary=SimpleNamespace(
            followers=10, repos=SimpleNamespace(public=2, private=4),
            totals=SimpleNamespace(stars=12, forks=1),
        ),
        contributions=SimpleNamespace(monthly={"2026-11": 12, "2026-12": 8}, restricted=3),
        languages=SimpleNamespace(bytes=[SimpleNamespace(language="Python", bytes=140)]),
    )


@pytest.fixture
async def account(monkeypatch):
    db = AsyncMock()
    user = User(id=17, login="dev")
    db.get.return_value = user
    cache = AsyncMock()
    cache.get.return_value = b"17"

    async def scan(match, count):
        assert match == "me:17:*"
        yield b"me:17:previous:repos"
        yield b"me:17:current:summary"

    cache.scan_iter = scan
    settings = Settings(_env_file=None, frontend_url="https://test")
    for dependency, override in (
        (get_settings, lambda: settings),
        (get_db_session, lambda: db),
        (redis_dependency, lambda: cache),
    ):
        monkeypatch.setitem(app.dependency_overrides, dependency, override)
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="https://test"
    ) as client:
        yield client, db, cache, user


async def test_private_routes_require_session(account):
    client, db, cache, _ = account
    for method, path in (("GET", "snapshots"), ("POST", "snapshots"), ("DELETE", "account")):
        r = await client.request(method, "/api/me/" + path, json={"login": "dev"})
        assert r.status_code == 401
    db.delete.assert_not_awaited()
    cache.delete.assert_not_awaited()


async def test_snapshot_insert_retry_and_read_scope(account, monkeypatch):
    client, db, cache, user = account
    client.cookies.set("dp_session", "current")
    monkeypatch.setitem(app.dependency_overrides, get_github_client, lambda: MagicMock())
    load = AsyncMock(return_value=dashboard())
    monkeypatch.setattr(history, "load_dashboard", load)
    db.scalar.side_effect = [1, None]
    for _ in range(2):
        assert (await client.post("/api/me/snapshots")).status_code == 204
    sql = db.scalar.await_args.args[0].compile(dialect=dialect())
    assert "ON CONFLICT ON CONSTRAINT uq_snapshots_user_day DO NOTHING" in str(sql)
    assert sql.params["user_id"] == user.id and sql.params["contributions_year"] == 20
    assert sql.params["languages"] == {"Python": 140}
    db.execute.assert_awaited_once()
    user.last_snapshot_at = NOW
    assert not await history.capture(user, db, MagicMock(), cache)
    assert load.await_count == 2

    row = history.observation(dashboard(), NOW)
    db.scalars.return_value = MagicMock()
    db.scalars.return_value.all.return_value = [row]
    result = await client.get("/api/me/snapshots")
    assert result.json()[0]["private_repos"] == 4
    assert "no-store" in result.headers["cache-control"]
    query = db.scalars.await_args.args[0].compile(dialect=dialect())
    assert query.params["user_id_1"] == 17 and "ORDER BY snapshots.day DESC" in str(query)


async def test_delete_requires_origin_and_exact_confirmation(account):
    client, db, cache, user = account
    client.cookies.set("dp_session", "current")
    async def delete(origin, login):
        return await client.request("DELETE", "/api/me/account", headers={"Origin": origin},
                                    json={"login": login})

    assert (await delete("https://other", "dev")).status_code == 403
    assert (await delete("https://test", "other")).status_code == 400
    db.delete.assert_not_awaited()
    cache.delete.assert_not_awaited()
    result = await delete("https://test", "dev")
    assert result.status_code == 204 and "Max-Age=0" in result.headers["set-cookie"]
    db.delete.assert_awaited_once_with(user)
    db.commit.assert_awaited_once()
    cache.delete.assert_any_await(b"me:17:previous:repos", b"me:17:current:summary")
    cache.delete.assert_any_await("session:current")
    db.get.return_value = None
    client.cookies.set("dp_session", "another-device")
    assert (await client.get("/api/me/snapshots")).status_code == 401


async def test_daily_job_continues_after_failure(monkeypatch):
    db = AsyncMock()
    db.scalars.return_value = MagicMock()
    db.scalars.return_value.all.return_value = [1, 2, 3]
    db.get.side_effect = [User(id=1), User(id=2), None]
    factory = MagicMock()
    factory.return_value.__aenter__.return_value = db

    async def client(*args):
        yield MagicMock()

    capture = AsyncMock(side_effect=[ValueError("failed"), True])
    monkeypatch.setattr(snapshots, "get_session_factory", lambda: factory)
    monkeypatch.setattr(snapshots, "get_settings", lambda: Settings(_env_file=None))
    monkeypatch.setattr(snapshots, "get_redis", lambda settings: MagicMock())
    monkeypatch.setattr(snapshots, "get_github_client", client)
    monkeypatch.setattr(snapshots, "capture", capture)
    monkeypatch.setattr(snapshots.asyncio, "sleep", AsyncMock())
    assert await snapshots.run() == 1
    assert [call.args[0].id for call in capture.await_args_list] == [1, 2]
