"""Small asynchronous GitHub REST client with pagination and ETag support."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any
from urllib.parse import urljoin

import httpx

GITHUB_API = "https://api.github.com"
USER_AGENT = "DevStats/0.1"


@dataclass(frozen=True)
class RateLimit:
    """Rate limit values exposed by a GitHub response."""

    remaining: int | None
    reset_at: int | None


class GitHubAPIError(RuntimeError):
    """A non-success response from GitHub, including rate-limit failures."""

    def __init__(self, status_code: int, message: str, rate_limit: RateLimit) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.rate_limit = rate_limit


class GitHubClient:
    """Issue async REST requests without exposing token details to callers."""

    def __init__(
        self,
        token: str | None = None,
        *,
        http_client: httpx.AsyncClient | None = None,
        base_url: str = GITHUB_API,
    ) -> None:
        self._token = token
        self._base_url = base_url.rstrip("/") + "/"
        self._owns_client = http_client is None
        self._http = http_client or httpx.AsyncClient(
            timeout=httpx.Timeout(20.0),
            headers={"Accept": "application/vnd.github+json", "User-Agent": USER_AGENT},
        )
        self._etag_cache: dict[str, tuple[str, Any, str | None]] = {}
        self.rate_limit = RateLimit(remaining=None, reset_at=None)

    async def __aenter__(self) -> GitHubClient:
        return self

    async def __aexit__(self, *_: object) -> None:
        await self.aclose()

    async def aclose(self) -> None:
        if self._owns_client:
            await self._http.aclose()

    def _headers(self, url: str) -> dict[str, str]:
        headers: dict[str, str] = {}
        if self._token:
            headers["Authorization"] = f"Bearer {self._token}"
        cached = self._etag_cache.get(url)
        if cached:
            headers["If-None-Match"] = cached[0]
        return headers

    def _update_rate_limit(self, response: httpx.Response) -> None:
        remaining = response.headers.get("X-RateLimit-Remaining")
        reset_at = response.headers.get("X-RateLimit-Reset")
        self.rate_limit = RateLimit(
            remaining=int(remaining) if remaining and remaining.isdigit() else None,
            reset_at=int(reset_at) if reset_at and reset_at.isdigit() else None,
        )

    async def graphql(
        self, query: str, *, variables: dict[str, str] | None = None
    ) -> dict[str, Any]:
        """Reject partial responses so incomplete calendars never enter the cache."""
        url = urljoin(self._base_url, "graphql")
        body: dict[str, Any] = {"query": query}
        if variables is not None:
            body["variables"] = variables
        response = await self._http.post(url, headers=self._headers(url), json=body)
        self._update_rate_limit(response)
        if response.is_error:
            status = response.status_code
            if status == 403 and self.rate_limit.remaining == 0:
                status = 429
            raise GitHubAPIError(status, "GitHub GraphQL request failed", self.rate_limit)
        payload = response.json()
        if not isinstance(payload, dict):
            raise ValueError("Invalid GraphQL response")
        if errors := payload.get("errors"):
            limited = any(
                isinstance(error, dict) and error.get("type") == "RATE_LIMITED"
                for error in errors
            )
            raise GitHubAPIError(429 if limited else 502, "GraphQL error", self.rate_limit)
        if not isinstance(payload.get("data"), dict):
            raise ValueError("Missing GraphQL data")
        return payload["data"]

    async def get(self, path_or_url: str) -> Any:
        """Fetch one JSON response, reusing a cached body after a 304."""
        url = path_or_url if path_or_url.startswith("https://") else urljoin(self._base_url, path_or_url.lstrip("/"))
        response = await self._http.get(url, headers=self._headers(url))
        self._update_rate_limit(response)
        if response.status_code == 304:
            cached = self._etag_cache.get(url)
            if cached is None:
                raise GitHubAPIError(304, "GitHub returned 304 without a cached response", self.rate_limit)
            return cached[1]
        if response.status_code == 403 and self.rate_limit.remaining == 0:
            raise GitHubAPIError(429, "GitHub API rate limit exceeded", self.rate_limit)
        if response.is_error:
            message = "GitHub API request failed"
            try:
                message = response.json().get("message", message)
            except (ValueError, AttributeError):
                pass
            raise GitHubAPIError(response.status_code, message, self.rate_limit)
        body = response.json()
        etag = response.headers.get("ETag")
        if etag:
            self._etag_cache[url] = (etag, body, None)
        return body

    async def get_paginated(
        self,
        path: str,
        *,
        params: Mapping[str, str | int] | None = None,
    ) -> list[dict[str, Any]]:
        """Fetch all pages for a GitHub list endpoint (100 rows per page)."""
        url = urljoin(self._base_url, path.lstrip("/"))
        query = dict(params or {})
        query.setdefault("per_page", 100)
        results: list[dict[str, Any]] = []
        visited_urls: set[str] = set()
        while url:
            request_url = str(httpx.URL(url, params=query)) if query else str(httpx.URL(url))
            if request_url in visited_urls:
                raise GitHubAPIError(502, "GitHub pagination repeated a page URL", self.rate_limit)
            visited_urls.add(request_url)
            request_options: dict[str, Any] = {"headers": self._headers(request_url)}
            if query:
                request_options["params"] = query
            response = await self._http.get(url, **request_options)
            self._update_rate_limit(response)
            if response.status_code == 304:
                cached = self._etag_cache.get(request_url)
                if cached is None:
                    raise GitHubAPIError(304, "GitHub returned 304 without a cached response", self.rate_limit)
                page = cached[1]
                next_url = cached[2]
            else:
                page = None
                next_url = None
            if response.status_code == 403 and self.rate_limit.remaining == 0:
                raise GitHubAPIError(429, "GitHub API rate limit exceeded", self.rate_limit)
            if response.is_error and response.status_code != 304:
                raise GitHubAPIError(response.status_code, "GitHub API request failed", self.rate_limit)
            if page is None:
                page = response.json()
                next_url = response.links.get("next", {}).get("url")
                etag = response.headers.get("ETag")
                if etag:
                    self._etag_cache[request_url] = (etag, page, next_url)
            if not isinstance(page, list):
                raise GitHubAPIError(response.status_code, "Expected a GitHub list response", self.rate_limit)
            results.extend(page)
            url = next_url or ""
            query = {}  # Link URLs already contain the next page's query string.
        return results

    async def get_repo_languages(self, owner: str, repo: str) -> dict[str, int]:
        """Return language byte counts for one repository."""
        result = await self.get(f"repos/{owner}/{repo}/languages")
        if not isinstance(result, dict):
            raise GitHubAPIError(502, "Expected GitHub language byte counts", self.rate_limit)
        return {str(name): int(byte_count) for name, byte_count in result.items()}
