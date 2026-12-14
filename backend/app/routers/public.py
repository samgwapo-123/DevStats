"""Anonymous analytics using only server-configured public credentials."""

import asyncio
from collections.abc import AsyncIterator
from datetime import datetime, timezone
from typing import Annotated, Any

import httpx
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, StringConstraints
from redis.asyncio import Redis
from redis.exceptions import RedisError

from app.config import Settings, get_settings
from app.github.client import GitHubAPIError, GitHubClient
from app.routers.auth import redis_dependency
from app.schemas.me import MeLanguages
from app.schemas.public import Comparison, PublicContributions, PublicSummary
from app.services.aggregation import aggregate_contributions, aggregate_languages, aggregate_summary

router = APIRouter(prefix="/api", tags=["public"])
Login = Annotated[str, StringConstraints(
    max_length=39, pattern=r"^[A-Za-z0-9]+(-[A-Za-z0-9]+)*$"
)]
Cache = Annotated[Redis, Depends(redis_dependency)]
HOUR = 3600


async def public_client(settings: Annotated[Settings, Depends(get_settings)]) -> AsyncIterator[GitHubClient]:
    if not settings.github_public_token:
        raise HTTPException(503, "Public profiles are not configured yet.")
    async with GitHubClient(settings.github_public_token) as client:
        try:
            yield client
        except GitHubAPIError as exc:
            if exc.status_code == 404:
                raise HTTPException(404, {"code": "user_not_found", "message": "GitHub user not found."}) from None
            if exc.status_code == 429:
                raise HTTPException(429, {"code": "rate_limited", "message": "GitHub rate limit reached. Try again later."}) from None
            raise HTTPException(502, "Public GitHub data is unavailable.") from None
        except RedisError:
            raise HTTPException(503, "Public profile cache is unavailable.") from None
        except (httpx.HTTPError, ValueError, TypeError, KeyError, AttributeError):
            raise HTTPException(502, "Public GitHub data is unavailable.") from None


Client = Annotated[GitHubClient, Depends(public_client)]


async def repositories(client: GitHubClient, login: str) -> list[dict[str, Any]]:
    rows = await client.get_paginated(f"users/{login}/repos", params={"type": "owner", "sort": "pushed"})
    # Require both visibility signals before ranking or making language requests.
    return [row for row in rows if row.get("private") is False and row.get("visibility") == "public"]


async def save(cache: Redis, key: str, result: BaseModel, ttl: int = HOUR) -> None:
    await cache.set(key, result.model_dump_json(), ex=ttl)


@router.get("/public/{username}/summary")
async def summary(username: Login, client: Client, cache: Cache) -> PublicSummary:
    login = username.lower()
    key = f"pub:{login}:summary"
    if raw := await cache.get(key):
        return PublicSummary.model_validate_json(raw).model_copy(update={"cached": True})
    profile = await client.get(f"users/{login}")
    rows = await repositories(client, login)
    result = PublicSummary(
        **aggregate_summary(profile, rows, public_only=True), fetched_at=datetime.now(timezone.utc)
    )
    await save(cache, key, result)
    return result


@router.get("/compare")
async def compare(a: Login, b: Login, client: Client, cache: Cache) -> Comparison:
    return Comparison(a=await summary(a, client, cache), b=await summary(b, client, cache))


@router.get("/public/{username}/languages")
async def languages(username: Login, client: Client, cache: Cache) -> MeLanguages:
    login = username.lower()
    key = f"pub:{login}:languages"
    if raw := await cache.get(key):
        return MeLanguages.model_validate_json(raw).model_copy(update={"cached": True})
    rows = await repositories(client, login)
    targets = [row for row in rows if not row["fork"]]
    counts = {}
    # Bound outstanding requests and stop scheduling batches on upstream failure.
    for start in range(0, len(targets), 8):
        batch = targets[start:start + 8]
        values = await asyncio.gather(*(client.get_repo_languages(login, r["name"]) for r in batch))
        counts.update((r["full_name"].lower(), value) for r, value in zip(batch, values))
    result = MeLanguages(
        **aggregate_languages(rows, counts, public_only=True),
        fetched_at=datetime.now(timezone.utc), cached=False,
    )
    await save(cache, key, result)
    return result


@router.get("/public/{username}/contributions")
async def contributions(username: Login, client: Client, cache: Cache) -> PublicContributions:
    login = username.lower()
    key = f"pub:{login}:contrib"
    if raw := await cache.get(key):
        return PublicContributions.model_validate_json(raw).model_copy(update={"cached": True})
    data = await client.graphql("""
        query PublicCalendar($login: String!) {
          user(login: $login) {
            contributionsCollection {
              restrictedContributionsCount
              contributionCalendar {
                totalContributions
                weeks { contributionDays { date contributionCount } }
              }
            }
          }
        }
    """, variables={"login": login})
    if data["user"] is None:
        raise HTTPException(404, "GitHub user not found.")
    collection = data["user"]["contributionsCollection"]
    # GitHub provides no per-day restricted breakdown. Never publish mixed days.
    if collection["restrictedContributionsCount"] != 0:
        raise HTTPException(503, "A public-only calendar is unavailable.")
    calendar = aggregate_contributions(collection)
    result = PublicContributions(
        days=calendar["days"], monthly=calendar["monthly"],
        total=sum(calendar["monthly"].values()), fetched_at=datetime.now(timezone.utc),
    )
    await save(cache, key, result, 6 * HOUR)
    return result
