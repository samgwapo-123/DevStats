"""Public projections never include account access or restricted totals."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, NonNegativeInt

from app.schemas.me import ActivityCounts, ContributionDay, RepoSummary, Totals


class PublicCounts(BaseModel):
    public: int
    non_fork: int


class PublicRepo(RepoSummary):
    visibility: Literal["public"]


class PublicSummary(BaseModel):
    login: str
    name: str | None
    followers: int
    account_created: datetime | None
    repos: PublicCounts
    totals: Totals
    top_repos: list[PublicRepo]
    activity: ActivityCounts
    fetched_at: datetime
    cached: bool = False


class PublicContributions(BaseModel):
    total: NonNegativeInt
    days: list[ContributionDay]
    monthly: dict[str, int]
    fetched_at: datetime
    cached: bool = False


class Comparison(BaseModel):
    a: PublicSummary
    b: PublicSummary
