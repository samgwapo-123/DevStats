"""Authenticated GitHub repository analytics endpoints."""

import asyncio
import json
from collections.abc import AsyncIterator
from datetime import datetime, timezone
from typing import Annotated, Any, NoReturn

import httpx
from fastapi import APIRouter, Depends, HTTPException
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.renewal import access_token, reconnect
from app.config import Settings, get_settings
from app.db.models import User
from app.db.session import get_db_session
from app.github.client import GitHubAPIError, GitHubClient
from app.github.graphql import CONTRIBUTIONS
from app.routers.auth import get_current_user, redis_dependency
from app.schemas.me import Dashboard, MeContributions, MeLanguages, MeRepo, MeSummary
from app.services.aggregation import aggregate_contributions, aggregate_languages, aggregate_summary

router = APIRouter(prefix="/api/me", tags=["account"])
SUMMARY_TTL = 600
REPOS_TTL = 600
LANGUAGES_TTL = 3600
CONTRIBUTIONS_TTL = 3600
REFRESH_INTERVAL = 60


async def get_github_client(
    user: Annotated[User, Depends(get_current_user)],
    settings: Annotated[Settings, Depends(get_settings)],
    db: Annotated[AsyncSession, Depends(get_db_session)],
) -> AsyncIterator[GitHubClient]:
    """Resolve credentials before serving even a cached dashboard response."""
    try:
        token = await access_token(user, db, settings)
    except ValueError:
        raise HTTPException(503, "Stored GitHub credentials are unavailable") from None

    used = user.access_token_enc
    client = GitHubClient(token)
    try:
        yield client
    except GitHubAPIError as exc:
        if exc.status_code != 401:
            raise
        # A delayed 401 must not invalidate a newer login or rotation.
        await db.refresh(user, with_for_update=True)
        if user.access_token_enc == used:
            user.needs_reauth = True
        await db.commit()
        raise reconnect() from None
    finally:
        await client.aclose()


def _cache_key(user: User, name: str) -> str:
    # A fresh login may grant a different set of repositories.
    return f"me:{user.id}:{user.last_login_at}:{name}"


async def _cache_get(redis: Redis, key: str) -> Any | None:
    value = await redis.get(key)
    return json.loads(value) if value is not None else None


async def _cache_set(redis: Redis, key: str, value: Any, ttl: int) -> None:
    await redis.set(key, json.dumps(value, separators=(",", ":")), ex=ttl)


async def _repos(client: GitHubClient, redis: Redis, user: User) -> list[dict[str, Any]]:
    key = _cache_key(user, "repos")
    cached = await _cache_get(redis, key)
    if cached is not None:
        return cached
    repositories = await client.get_paginated(
        "user/repos",
        params={"affiliation": "owner", "visibility": "all", "sort": "pushed"},
    )
    rows = [MeRepo.model_validate(repo).model_dump(mode="json") for repo in repositories]
    await _cache_set(redis, key, rows, REPOS_TTL)
    return rows


async def _access(client: GitHubClient, github_id: int) -> str:
    page = 1
    while True:
        data = await client.get(f"user/installations?per_page=100&page={page}")
        for item in data["installations"]:
            if item["account"]["id"] == github_id and not item.get("suspended_at"):
                return "installed" if item["repository_selection"] == "all" else "partial"
        if not data["installations"] or page * 100 >= data["total_count"]:
            return "not_installed"
        page += 1


def _raise_github_error(exc: Exception) -> NoReturn:
    if isinstance(exc, GitHubAPIError) and exc.status_code == 401:
        raise exc
    if isinstance(exc, GitHubAPIError) and exc.status_code == 429:
        raise HTTPException(
            status_code=429,
            detail={"code": "rate_limited", "message": "GitHub's API rate limit was reached."},
        ) from exc
    raise HTTPException(
        status_code=502,
        detail={"code": "github_unavailable", "message": "GitHub could not provide your data."},
    ) from exc


@router.get("/summary", response_model=MeSummary)
async def summary(
    user: Annotated[User, Depends(get_current_user)],
    client: Annotated[GitHubClient, Depends(get_github_client)],
    redis: Annotated[Redis, Depends(redis_dependency)],
) -> dict[str, Any]:
    """Return profile totals and repository activity for the signed-in user."""
    key = _cache_key(user, "summary")
    cached = await _cache_get(redis, key)
    if cached is not None:
        cached["cached"] = True
        return cached
    try:
        profile = await client.get("user")
        repositories = await _repos(client, redis, user)
        result = aggregate_summary(profile, repositories)
        result["private_access"] = await _access(client, user.github_id)
    except (GitHubAPIError, httpx.HTTPError, ValueError) as exc:
        _raise_github_error(exc)
    result.update(fetched_at=datetime.now(timezone.utc).isoformat(), cached=False)
    await _cache_set(redis, key, result, SUMMARY_TTL)
    return result


@router.get("/repos", response_model=list[MeRepo])
async def repositories(
    user: Annotated[User, Depends(get_current_user)],
    client: Annotated[GitHubClient, Depends(get_github_client)],
    redis: Annotated[Redis, Depends(redis_dependency)],
) -> list[dict[str, Any]]:
    """Return the signed-in user's public and authorized private repositories."""
    try:
        return await _repos(client, redis, user)
    except (GitHubAPIError, httpx.HTTPError, ValueError) as exc:
        _raise_github_error(exc)


@router.get("/languages", response_model=MeLanguages)
async def languages(
    user: Annotated[User, Depends(get_current_user)],
    client: Annotated[GitHubClient, Depends(get_github_client)],
    redis: Annotated[Redis, Depends(redis_dependency)],
) -> dict[str, Any]:
    """Aggregate language bytes across non-fork repositories visible to the user."""
    key = _cache_key(user, "languages")
    cached = await _cache_get(redis, key)
    if cached is not None:
        cached["cached"] = True
        return cached

    try:
        repos = await _repos(client, redis, user)
        targets = [repo for repo in repos if not repo.get("fork", False)]
        limit = asyncio.Semaphore(8)

        async def fetch_languages(repo: dict[str, Any]) -> tuple[str, dict[str, int]]:
            async with limit:
                name = str(repo.get("full_name", ""))
                owner, repo_name = name.split("/", 1)
                result = await client.get_repo_languages(owner, repo_name)
                return name.lower(), result

        language_results = await asyncio.gather(*(fetch_languages(repo) for repo in targets))
    except (GitHubAPIError, httpx.HTTPError, ValueError) as exc:
        _raise_github_error(exc)

    result = aggregate_languages(repos, dict(language_results))
    result.update(fetched_at=datetime.now(timezone.utc).isoformat(), cached=False)
    await _cache_set(redis, key, result, LANGUAGES_TTL)
    return result


@router.get("/contributions")
async def contributions(
    user: Annotated[User, Depends(get_current_user)],
    client: Annotated[GitHubClient, Depends(get_github_client)],
    redis: Annotated[Redis, Depends(redis_dependency)],
) -> MeContributions:
    key = _cache_key(user, "contrib")
    cached = await _cache_get(redis, key)
    if cached is not None:
        return MeContributions.model_validate({**cached, "cached": True})
    try:
        data = await client.graphql(CONTRIBUTIONS)
        result = MeContributions(
            **aggregate_contributions(data["viewer"]["contributionsCollection"]),
            fetched_at=datetime.now(timezone.utc),
        )
    except (GitHubAPIError, httpx.HTTPError, ValueError, KeyError, TypeError) as exc:
        _raise_github_error(exc)
    await _cache_set(redis, key, result.model_dump(mode="json"), CONTRIBUTIONS_TTL)
    return result


@router.post("/refresh")
async def refresh(
    user: Annotated[User, Depends(get_current_user)],
    client: Annotated[GitHubClient, Depends(get_github_client)],
    redis: Annotated[Redis, Depends(redis_dependency)],
) -> Dashboard:
    """Limit refreshes per account across sessions and invalidate only this login's data."""
    lock = f"me:{user.id}:refresh_lock"
    if not await redis.set(lock, "1", nx=True, ex=REFRESH_INTERVAL):
        raise HTTPException(
            429,
            {"code": "refresh_too_soon", "message": "Please wait before refreshing again."},
            headers={"Retry-After": str(max(1, await redis.ttl(lock)))},
        )
    names = ("repos", "summary", "languages", "contrib")
    await redis.delete(*(_cache_key(user, name) for name in names))
    return await load_dashboard(user, client, redis)


async def load_dashboard(user: User, client: GitHubClient, redis: Redis) -> Dashboard:
    # Summary fills the shared repository cache before language requests begin.
    return Dashboard.model_validate({
        "summary": await summary(user, client, redis),
        "repositories": await repositories(user, client, redis),
        "languages": await languages(user, client, redis),
        "contributions": await contributions(user, client, redis),
    })
