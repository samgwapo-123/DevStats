"""Redis-backed OAuth state and browser session primitives."""

import secrets

from redis.asyncio import Redis

OAUTH_STATE_TTL_SECONDS = 600
SESSION_TTL_SECONDS = 7 * 24 * 60 * 60


def new_opaque_id() -> str:
    """Return a cryptographically random URL-safe identifier."""
    return secrets.token_urlsafe(32)


class SessionStore:
    """Store single-use OAuth state and user sessions in Redis."""

    def __init__(self, redis: Redis) -> None:
        self._redis = redis

    async def create_oauth_state(self) -> str:
        """Create a one-time CSRF state value with a ten-minute lifetime."""
        state = new_opaque_id()
        await self._redis.set(f"oauth:state:{state}", "1", ex=OAUTH_STATE_TTL_SECONDS)
        return state

    async def consume_oauth_state(self, state: str) -> bool:
        """Atomically verify and delete a state value so it cannot be replayed."""
        return bool(await self._redis.eval("return redis.call('DEL', KEYS[1])", 1, f"oauth:state:{state}"))

    async def create_session(self, user_id: int) -> str:
        """Create a random session identifier mapped to a database user id."""
        session_id = new_opaque_id()
        await self._redis.set(f"session:{session_id}", str(user_id), ex=SESSION_TTL_SECONDS)
        return session_id

    async def get_user_id(self, session_id: str) -> int | None:
        """Resolve a session id to its user id, returning None for invalid sessions."""
        value = await self._redis.get(f"session:{session_id}")
        try:
            return int(value) if value is not None else None
        except (TypeError, ValueError):
            return None

    async def delete_session(self, session_id: str) -> None:
        """Delete a browser session from Redis."""
        await self._redis.delete(f"session:{session_id}")
