"""Response schemas for the authenticated user's dashboard."""

from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, NonNegativeInt


class RepoCounts(BaseModel):
    public: int
    private: int
    non_fork: int


class Totals(BaseModel):
    stars: int
    forks: int


class RepoSummary(BaseModel):
    name: str
    stars: int
    forks: int
    language: str | None
    visibility: str


class ActivityCounts(BaseModel):
    active: int
    recent: int
    stale: int


class MeSummary(BaseModel):
    private_access: Literal["installed", "partial", "not_installed"]
    login: str
    name: str | None
    avatar_url: str | None
    followers: int
    account_created: datetime | None
    repos: RepoCounts
    totals: Totals
    top_repos: list[RepoSummary]
    activity: ActivityCounts
    fetched_at: datetime
    cached: bool


class MeRepo(BaseModel):
    model_config = ConfigDict(extra="ignore")

    id: int
    name: str
    full_name: str
    description: str | None = None
    visibility: str
    private: bool
    fork: bool
    html_url: str
    language: str | None = None
    stargazers_count: int
    forks_count: int
    pushed_at: datetime | None = None


class LanguageBytes(BaseModel):
    language: str
    bytes: int


class MeLanguages(BaseModel):
    bytes: list[LanguageBytes]
    repository_counts: dict[str, int]
    fetched_at: datetime
    cached: bool


class ContributionDay(BaseModel):
    day: date
    count: NonNegativeInt


class MeContributions(BaseModel):
    total: NonNegativeInt
    restricted: NonNegativeInt
    days: list[ContributionDay]
    monthly: dict[str, int]
    fetched_at: datetime
    cached: bool = False


class Dashboard(BaseModel):
    summary: MeSummary
    repositories: list[MeRepo]
    languages: MeLanguages
    contributions: MeContributions
