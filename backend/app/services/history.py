"""Private daily history shared by the dashboard and scheduled worker."""

from datetime import date, datetime, timezone

from pydantic import BaseModel, ConfigDict
from redis.asyncio import Redis
from sqlalchemy import select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Snapshot, User
from app.github.client import GitHubClient
from app.routers.me import load_dashboard
from app.schemas.me import Dashboard


class Observation(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    day: date
    taken_at: datetime
    followers: int
    public_repos: int
    private_repos: int
    total_stars: int
    total_forks: int
    contributions_year: int
    private_contributions: int
    languages: dict[str, int]


def observation(data: Dashboard, now: datetime) -> Observation:
    summary = data.summary
    return Observation(
        day=now.date(), taken_at=now, followers=summary.followers,
        public_repos=summary.repos.public, private_repos=summary.repos.private,
        total_stars=summary.totals.stars, total_forks=summary.totals.forks,
        contributions_year=sum(data.contributions.monthly.values()),
        private_contributions=data.contributions.restricted,
        languages={item.language: item.bytes for item in data.languages.bytes},
    )


async def capture(user: User, db: AsyncSession, client: GitHubClient, cache: Redis) -> bool:
    now = datetime.now(timezone.utc)
    if user.last_snapshot_at and user.last_snapshot_at.astimezone(timezone.utc).date() >= now.date():
        return False
    data = await load_dashboard(user, client, cache)
    point = observation(data, now)
    # The unique index arbitrates simultaneous dashboard and scheduled captures.
    stmt = insert(Snapshot).values(user_id=user.id, **point.model_dump()).on_conflict_do_nothing(
        constraint="uq_snapshots_user_day"
    ).returning(Snapshot.id)
    created = await db.scalar(stmt)
    if created is not None:
        await db.execute(update(User).where(
            User.id == user.id,
            (User.last_snapshot_at.is_(None)) | (User.last_snapshot_at < now),
        ).values(last_snapshot_at=now))
    await db.commit()
    return created is not None


async def history(db: AsyncSession, user_id: int, limit: int = 365) -> list[Observation]:
    rows = await db.scalars(select(Snapshot).where(
        Snapshot.user_id == user_id
    ).order_by(Snapshot.day.desc()).limit(limit))
    return [Observation.model_validate(row) for row in reversed(rows.all())]
