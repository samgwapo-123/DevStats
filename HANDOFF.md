# DevStats handoff

## Current goal

Start Phase 2 on the existing `phase-2` branch, which tracks `origin/phase-2`. The verified Phase 1 MVP is on `main` at `ff8723e`. Only documentation has changed since then. Start with automatic token renewal. See `DevStats-HANDOFF.md` sections 3, 9 and 11 for the design.

## What works

- On 2026-12-13, live sign-in succeeded through Next.js and FastAPI. Supabase and Upstash health checks passed. Alembic applied the users table and row security through `20261213_02`.
- The GitHub App has read-only Metadata and Contents access to all repositories. After installation and a fresh login, repository IDs, visibility, totals and language bytes matched GitHub for public and private repositories. No additional service setup is needed for Phase 2.
- The last recorded run passed 14 backend tests and the Next.js production build. The tests use mocked GitHub responses. Live checks confirmed signed-out API requests returned 401 and a separate browser showed the sign-in prompt.

## What's broken or unknown

- `backend/app/routers/auth.py` stores encrypted token pairs and expiry times. `get_github_client` in `backend/app/routers/me.py` currently returns 401 on expiry. It does not renew tokens or persist a revoked authorization.
- Authenticated logout passed with mocks. The live session was invalidated directly in Redis, so the original browser's sign-out button remains unverified.
- The public token is only needed in Phase 3. Rotate previously shared credentials before deployment. The earlier manual scan was limited and Gitleaks was unavailable.

## Key decisions

- Use plain branch names such as `phase-2` and `phase-3`. Commit focused changes using Conventional Commits and push to the phase branch.
- Run backend tests, the frontend production build and live checks of new and existing flows. Share the commit summary and results with Psalm. Wait for his explicit instruction after review before merging or pushing to `main`.
- Keep all secrets in ignored `backend/.env`; never stage or commit it.
- Use Supabase shared Session pooler (port 5432) with asyncpg and TLS; avoid transaction pooling for this backend.
- Use Upstash TCP `rediss://` with redis-py asyncio and explicit timeouts.
- Keep GitHub access server-side and request read-only GitHub App permissions. Public aggregation must omit private repo details and counts.
- Preserve strict phase order: continue with Phase 2 before public profiles.

## Next 3 tasks

1. Refresh GitHub tokens within five minutes of expiry. Serialize concurrent refreshes per user, store the new encrypted pair and expiries together, and set `needs_reauth` on revoked or expired authorization. Cover rotation and failure with mocks.
2. Add authenticated GitHub GraphQL fetching and `GET /api/me/contributions`. Cache for one hour and render the heatmap and monthly contribution totals. Keep restricted counts private.
3. Add `POST /api/me/refresh` with a 60-second per-user Redis lock. Invalidate only that user's dashboard caches, refetch and update the dashboard's timestamp and activity breakdown.
