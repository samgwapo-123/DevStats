"""Redis connectivity helper for health checks and future cache operations."""

import logging

from redis.asyncio import Redis


async def check_redis_connection(redis_url: str) -> bool:
    """Ping Redis using TLS when the URL uses ``rediss://``; never expose its credentials."""
    client = Redis.from_url(
        redis_url,
        socket_connect_timeout=5,
        socket_timeout=5,
    )
    try:
        return bool(await client.ping())
    except Exception as exc:
        logging.getLogger(__name__).warning("Redis health check failed: %s", type(exc).__name__)
        return False
    finally:
        await client.aclose()
