"""Async SQLAlchemy engine and request-scoped sessions."""

from collections.abc import AsyncIterator
from functools import lru_cache

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.config import get_settings


@lru_cache
def get_session_factory() -> async_sessionmaker[AsyncSession]:
    """Build one async session factory from the configured PostgreSQL URL."""
    database_url = get_settings().database_url
    if not database_url:
        raise RuntimeError("DATABASE_URL is required for database operations")
    engine = create_async_engine(database_url, pool_pre_ping=True, hide_parameters=True, connect_args={"ssl": "require"})
    return async_sessionmaker(engine, expire_on_commit=False)


async def get_db_session() -> AsyncIterator[AsyncSession]:
    """Yield a request-scoped session and always close it afterward."""
    factory = get_session_factory()
    async with factory() as session:
        yield session
