"""Authenticated GitHub repository analytics endpoints."""

import asyncio
import json
from collections.abc import AsyncIterator
from datetime import datetime, timezone
from typing import Annotated, Any, NoReturn

import httpx
from fastapi import APIRouter, Depends, HTTPException
from redis.asyncio import Redis

from app.auth.crypto import TokenCipher
from app.config import Settings, get_settings
from app.db.models import User
from app.github.client import GitHubAPIError, GitHubClient
from app.routers.auth import get_current_user, redis_dependency
from app.schemas.me import MeLanguages, MeRepo, MeSummary
from app.services.aggregation import aggregate_languages, aggregate_summary

router = APIRouter(prefix="/api/me", tags=["account"])
SUMMARY_TTL = 600
REPOS_TTL = 600
LANGUAGES_TTL = 3600


async def get_github_client(
    user: Annotated[User, Depends(get_current_user)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> AsyncIterator[GitHubClient]:
    """Decrypt the signed-in user's token and provide a request-scoped GitHub client."""
    if user.needs_reauth:
        raise HTTPException(
            status_code=401,
            detail={"code": "reauth_required", "message": "Reconnect your GitHub account."},
        )
    if not user.access_token_enc:
        raise HTTPException(status_code=401, detail="Authentication required")
    if user.access_token_expires_at and user.access_token_expires_at <= datetime.now(timezone.utc):
        raise HTTPException(
            status_code=401,
            detail={"code": "reauth_required", "message": "Reconnect your GitHub account."},
        )
    if not settings.token_encryption_key:
        raise HTTPException(status_code=503, detail="Token encryption is not configured")
    try:
        token = TokenCipher(settings.token_encryption_key).decrypt(user.access_token_enc)
    except ValueError as exc:
        raise HTTPException(status_code=503, detail="Stored GitHub token cannot be decrypted") from exc

    client = GitHubClient(token)
    try:
        yield client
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
        raise HTTPException(401, {"code": "reauth_required", "message": "Reconnect GitHub."}) from exc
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
