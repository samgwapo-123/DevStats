"""Run once per day from the backend directory with python -m app.jobs.snapshots."""

import asyncio
from contextlib import asynccontextmanager

from sqlalchemy import select

from app.config import get_settings
from app.db.models import User
from app.db.session import get_session_factory
from app.routers.auth import get_redis
from app.routers.me import get_github_client
from app.services.history import capture


async def run() -> int:
    settings = get_settings()
    factory = get_session_factory()
    async with factory() as db:
        ids = (await db.scalars(select(User.id).where(
            User.needs_reauth.is_(False), User.access_token_enc.is_not(None)
        ).order_by(User.id))).all()
    failures = saved = 0
    async with get_redis(settings) as cache:
        for index, user_id in enumerate(ids):
            if index:
                await asyncio.sleep(1)
            try:
                async with factory() as db:
                    user = await db.get(User, user_id)
                    if user is None or user.needs_reauth:
                        continue
                    async with asynccontextmanager(get_github_client)(user, settings, db) as client:
                        saved += int(await capture(user, db, client, cache))
            except Exception as exc:
                # Do not log upstream messages, SQL parameters or credentials.
                print(f"Snapshot failed for account {user_id} ({type(exc).__name__})")
                failures += 1
    print(f"Saved {saved} snapshots, {failures} failures")
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(asyncio.run(run()))
