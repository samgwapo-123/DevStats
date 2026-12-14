import json
from pathlib import Path
from unittest.mock import AsyncMock

import httpx
import pytest

from app.config import Settings, get_settings
from app.github.client import GitHubClient
from app.main import app
from app.routers import public

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.fixture
async def visitor(monkeypatch):
    settings = Settings(_env_file=None, github_public_token="public-test")
    cache = {}
    redis = AsyncMock()

    def put(key, value, ex):
        assert key.startswith("pub:") and key == key.lower()
        assert ex == (21600 if key.endswith(":contrib") else 3600)
        cache[key] = value

    redis.set.side_effect = put
    redis.get.side_effect = cache.get
    monkeypatch.setitem(app.dependency_overrides, get_settings, lambda: settings)
    monkeypatch.setitem(app.dependency_overrides, public.redis_dependency, lambda: redis)
    requests = []

    def respond(request):
        assert request.headers["authorization"] == "Bearer public-test"
        path = request.url.path
        requests.append(path)
        if path == "/users/missing":
            return httpx.Response(404, json={"message": "internal detail"})
        if path == "/users/limited":
            return httpx.Response(403, headers={"X-RateLimit-Remaining": "0"})
        if path == "/graphql":
            login = json.loads(request.content)["variables"]["login"]
            user = json.loads((FIXTURES / "contributions.json").read_text())["viewer"]
            if login == "sample-dev":
                user["contributionsCollection"]["restrictedContributionsCount"] = 0
            return httpx.Response(200, json={"data": {"user": user}})
        if path.endswith("/repos"):
            rows = json.loads((FIXTURES / "repos.json").read_text())
            for row in rows:
                row["visibility"] = "private" if row["private"] else "public"
            rows.extend([dict(rows[2], private=False), {"private": False}, {"visibility": "public"}])
            return httpx.Response(200, json=rows)
        if path.startswith("/repos/"):
            assert path in ("/repos/sample-dev/web-app/languages", "/repos/sample-dev/tools/languages")
            return httpx.Response(200, json={"Python": 15})
        assert path.startswith("/users/")
        profile = json.loads((FIXTURES / "profile.json").read_text())
        return httpx.Response(200, json=dict(profile, login=path.split("/")[-1], private_repos=123))

    async with httpx.AsyncClient(transport=httpx.MockTransport(respond)) as upstream:
        monkeypatch.setattr(public, "GitHubClient", lambda token: GitHubClient(token, http_client=upstream))
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://test",
            cookies={"dp_session": "ignore-me"},
        ) as client:
            yield client, cache, requests, settings
    assert all(call.args[0].startswith("pub:") for call in redis.get.await_args_list)


async def test_public_routes_isolate_cache_and_exclude_private_data(visitor):
    client, cache, requests, _ = visitor
    for endpoint in ("summary", "languages", "contributions"):
        response = await client.get(f"/api/public/Sample-Dev/{endpoint}")
        assert response.status_code == 200, response.text
        assert not response.json()["cached"]
        before = len(requests)
        hit = await client.get(f"/api/public/sample-dev/{endpoint}")
        assert hit.json()["cached"] and len(requests) == before
    comparison = (await client.get("/api/compare?a=sample-dev&b=other")).json()
    assert comparison["a"]["cached"] and comparison["b"]["login"] == "other"
    assert comparison["a"]["repos"] == {"public": 3, "non_fork": 2}
    assert comparison["a"]["totals"] == {"stars": 16, "forks": 4}
    assert json.loads(cache["pub:sample-dev:languages"])["bytes"] == [{"language": "Python", "bytes": 30}]
    assert json.loads(cache["pub:sample-dev:contrib"])["monthly"] == {"2025-12": 2, "2026-01": 4}
    for forbidden in ("private", "restricted", "secret-project", "Rust", "public-test"):
        assert forbidden not in json.dumps([cache, comparison])


async def test_mixed_calendar_is_never_published_or_cached(visitor):
    client, cache, _, _ = visitor
    response = await client.get("/api/public/mixed/contributions")
    assert response.status_code == 503 and "days" not in response.text
    assert not cache


async def test_public_errors_and_no_credential_fallback(visitor):
    client, cache, requests, settings = visitor
    assert (await client.get("/api/compare?a=wrong:login&b=test")).status_code == 422
    assert (await client.get("/api/public/-bad/summary")).status_code == 422
    assert not requests
    missing = await client.get("/api/public/missing/summary")
    assert missing.status_code == 404 and "internal detail" not in missing.text
    assert (await client.get("/api/public/limited/summary")).status_code == 429
    settings.github_public_token = None
    assert (await client.get("/api/public/sample-dev/summary")).status_code == 503
    assert requests == ["/users/missing", "/users/limited"] and not cache
