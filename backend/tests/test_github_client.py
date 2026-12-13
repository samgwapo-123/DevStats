import httpx
import pytest

from app.github.client import GitHubAPIError, GitHubClient


@pytest.mark.parametrize("kind,status", [("RATE_LIMITED", 429), ("FORBIDDEN", 502)])
async def test_graphql_rejects_partial_data(kind: str, status: int) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.method == "POST" and request.url.path == "/graphql"
        assert request.headers["Authorization"] == "Bearer sample"
        return httpx.Response(200, json={"data": {"viewer": None}, "errors": [{"type": kind}]})

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as http:
        with pytest.raises(GitHubAPIError) as error:
            await GitHubClient("sample", http_client=http).graphql("{viewer{login}}")
        assert error.value.status_code == status


@pytest.mark.asyncio
async def test_get_uses_etag_and_returns_cached_body_for_304() -> None:
    requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        if len(requests) == 1:
            return httpx.Response(200, headers={"ETag": 'W/"abc"'}, json={"login": "octo"})
        return httpx.Response(304, headers={"X-RateLimit-Remaining": "4999"})

    client = GitHubClient("token", http_client=httpx.AsyncClient(transport=httpx.MockTransport(handler)))
    first = await client.get("/user")
    second = await client.get("/user")

    assert first == second == {"login": "octo"}
    assert requests[1].headers["If-None-Match"] == 'W/"abc"'
    await client.aclose()


@pytest.mark.asyncio
async def test_paginated_follows_link_header() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.params.get("page") == "2":
            return httpx.Response(200, json=[{"id": 2}])
        return httpx.Response(
            200,
            headers={"Link": '<https://api.github.com/repos?page=2>; rel="next"'},
            json=[{"id": 1}],
        )

    client = GitHubClient(http_client=httpx.AsyncClient(transport=httpx.MockTransport(handler)))
    result = await client.get_paginated("/repos")

    assert result == [{"id": 1}, {"id": 2}]
    await client.aclose()


@pytest.mark.asyncio
async def test_rate_limit_failure_is_reported_as_429() -> None:
    def handler(_: httpx.Request) -> httpx.Response:
        return httpx.Response(403, headers={"X-RateLimit-Remaining": "0"}, json={"message": "limited"})

    client = GitHubClient(http_client=httpx.AsyncClient(transport=httpx.MockTransport(handler)))
    with pytest.raises(GitHubAPIError) as error:
        await client.get("/user")
    assert error.value.status_code == 429
    assert error.value.rate_limit.remaining == 0
    await client.aclose()
