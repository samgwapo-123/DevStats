"""Short-lived database connectivity check for the health endpoint."""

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
    except Exception:
        return False
    finally:
        await engine.dispose()
