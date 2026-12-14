"""SQLAlchemy models for persistent DevStats account data."""

from __future__ import annotations

from datetime import date, datetime

from sqlalchemy import BigInteger, Boolean, DateTime, ForeignKey, Integer, String, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """Base metadata for application tables and Alembic migrations."""


class User(Base):
    """A GitHub identity and its encrypted user authorization tokens."""

    __tablename__ = "users"
    __table_args__ = (UniqueConstraint("github_id", name="uq_users_github_id"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    github_id: Mapped[int] = mapped_column(BigInteger)
    login: Mapped[str] = mapped_column(String(39))
    name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    avatar_url: Mapped[str | None] = mapped_column(String(2048), nullable=True)
    access_token_enc: Mapped[str | None] = mapped_column(String, nullable=True)
    access_token_expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    refresh_token_enc: Mapped[str | None] = mapped_column(String, nullable=True)
    refresh_token_expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    needs_reauth: Mapped[bool] = mapped_column(
        Boolean, default=False, server_default="false", nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    last_login_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    last_snapshot_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class Snapshot(Base):
    """One private observation per account and UTC date."""

    __tablename__ = "snapshots"
    __table_args__ = (UniqueConstraint("user_id", "day", name="uq_snapshots_user_day"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    day: Mapped[date]
    taken_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    followers: Mapped[int]
    public_repos: Mapped[int]
    private_repos: Mapped[int]
    total_stars: Mapped[int]
    total_forks: Mapped[int]
    contributions_year: Mapped[int]
    private_contributions: Mapped[int]
    languages: Mapped[dict[str, int]] = mapped_column(JSONB)
