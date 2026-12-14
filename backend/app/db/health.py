"""Short-lived database connectivity check for the health endpoint."""

import logging

from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.pool import NullPool


async def check_database_connection(database_url: str) -> bool:
    """Run a connectivity query without exposing connection errors or secrets."""
    engine = create_async_engine(
        database_url,
        pool_pre_ping=True,
        poolclass=NullPool,
        connect_args={"timeout": 5, "ssl": "require"},
    )
    try:
        async with engine.connect() as connection:
            await connection.execute(text("SELECT 1"))
        return True
    except Exception as exc:
        # Driver messages can contain connection details. Log only exception classes.
        cause = exc.__cause__ or exc
        logging.getLogger(__name__).warning(
            "Database health check failed: %s (%s)", type(exc).__name__, type(cause).__name__
        )
        return False
    finally:
        await engine.dispose()
