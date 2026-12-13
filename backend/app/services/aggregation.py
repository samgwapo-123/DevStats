"""Pure functions that turn GitHub JSON responses into dashboard data."""

from __future__ import annotations

from collections import Counter
from datetime import datetime, timedelta, timezone
from typing import Any


def aggregate_contributions(collection: dict[str, Any]) -> dict[str, Any]:
    """Group calendar days by year and month without adding restricted events twice."""
    calendar = collection["contributionCalendar"]
    days = []
    monthly: Counter[str] = Counter()
    for week in calendar["weeks"]:
        for item in week["contributionDays"]:
            day = item["date"]
            count = item["contributionCount"]
            days.append({"day": day, "count": count})
            monthly[day[:7]] += count
    return {
        "total": calendar["totalContributions"],
        "restricted": collection["restrictedContributionsCount"],
        "days": days,
        "monthly": dict(sorted(monthly.items())),
    }


def _is_private(repo: dict[str, Any]) -> bool:
    return bool(repo.get("private", repo.get("visibility") == "private"))


def _timestamp(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    return parsed.replace(tzinfo=timezone.utc) if parsed.tzinfo is None else parsed


def aggregate_summary(
    profile: dict[str, Any],
    repositories: list[dict[str, Any]],
    *,
    public_only: bool = False,
    now: datetime | None = None,
) -> dict[str, Any]:
    """Aggregate profile and repository JSON into a privacy-aware summary."""
    visible_repos = [r for r in repositories if not (public_only and _is_private(r))]
    public_repos = [r for r in visible_repos if not _is_private(r)]
    private_repos = [] if public_only else [r for r in visible_repos if _is_private(r)]
    non_forks = [r for r in visible_repos if not r.get("fork", False)]
    point_in_time = now or datetime.now(timezone.utc)
    if point_in_time.tzinfo is None:
        point_in_time = point_in_time.replace(tzinfo=timezone.utc)
    active_cutoff = point_in_time - timedelta(days=30)
    recent_cutoff = point_in_time - timedelta(days=183)
    activity = Counter()
    for repo in non_forks:
        pushed = _timestamp(repo.get("pushed_at"))
        if pushed and pushed >= active_cutoff:
            activity["active"] += 1
        elif pushed and pushed >= recent_cutoff:
            activity["recent"] += 1
        else:
            activity["stale"] += 1

    top_repos = sorted(non_forks, key=lambda r: int(r.get("stargazers_count", 0)), reverse=True)[:5]
    repo_counts = {"public": len(public_repos), "non_fork": len(non_forks)}
    if not public_only:
        repo_counts["private"] = len(private_repos)

    return {
        "login": profile.get("login"),
        "name": profile.get("name"),
        "avatar_url": profile.get("avatar_url"),
        "followers": int(profile.get("followers", 0)),
        "account_created": profile.get("created_at"),
        "repos": repo_counts,
        "totals": {
            "stars": sum(int(r.get("stargazers_count", 0)) for r in non_forks),
            "forks": sum(int(r.get("forks_count", 0)) for r in non_forks),
        },
        "top_repos": [
            {
                "name": repo.get("name"),
                "stars": int(repo.get("stargazers_count", 0)),
                "forks": int(repo.get("forks_count", 0)),
                "language": repo.get("language"),
                "visibility": "private" if _is_private(repo) else "public",
            }
            for repo in top_repos
        ],
        "activity": {name: activity[name] for name in ("active", "recent", "stale")},
    }


def aggregate_languages(
    repositories: list[dict[str, Any]],
    language_bytes_by_repo: dict[str, dict[str, int]],
    *,
    public_only: bool = False,
) -> dict[str, Any]:
    """Aggregate language bytes and primary-language repo counts, with top 8 + Other."""
    repos = [
        repo for repo in repositories
        if not repo.get("fork", False) and not (public_only and _is_private(repo))
    ]
    byte_totals: Counter[str] = Counter()
    primary_counts: Counter[str] = Counter()
    for repo in repos:
        primary = repo.get("language")
        if primary:
            primary_counts[str(primary)] += 1
        key = str(repo.get("full_name", repo.get("name", ""))).lower()
        for language, count in language_bytes_by_repo.get(key, {}).items():
            byte_totals[str(language)] += int(count)

    ranked = byte_totals.most_common()
    visible = ranked[:8]
    other_bytes = sum(count for _, count in ranked[8:])
    if other_bytes:
        visible.append(("Other", other_bytes))
    return {
        "bytes": [{"language": language, "bytes": count} for language, count in visible],
        "repository_counts": dict(sorted(primary_counts.items())),
    }
