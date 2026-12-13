# DevStats handoff

## Current goal

Resume on `phase-2`. Commit `df2ce74` adds automatic token renewal there. The feature is pending review and `main` still runs Phase 1. Continue with authenticated contributions. Read `DevStats-HANDOFF.md` sections 3, 9 and 11–15.

## What works

- On 2026-12-13, live sign-in succeeded through Next.js and FastAPI. Supabase and Upstash health checks passed. Alembic applied the users table and row security through `20261213_02`.
- The GitHub App has read-only Metadata and Contents access to all repositories. After installation and a fresh login, repository IDs, visibility, totals and language bytes matched GitHub for public and private repositories. No additional service setup is needed for Phase 2.
- Phase 1 passed 14 tests. On `phase-2`, 20 backend tests and the Next.js production build passed. The tests use mocked GitHub responses. Live checks confirmed signed-out API requests returned 401 and a separate browser showed the sign-in prompt.
- The dashboard already loads summary, repositories and languages through `frontend/lib/api.ts`. It displays an update timestamp and basic activity counts. Extend those components. Existing Redis keys include the last login time (`me:{user_id}:{last_login_at}:{name}`).
- To resume locally, check ports 8000 and 3000 first. If stopped, run `..\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --no-access-log` from `backend` and `npm run dev` from `frontend` in separate PowerShell terminals. Open `http://localhost:3000`.

## What's broken or unknown

- On `phase-2`, the live GitHub identity and both service health checks passed. The token was still valid. Rotation, a competing refresh, rejection and retryable failures were checked with mocks only. Verify real renewal when due.
- Authenticated logout passed with mocks. An earlier session was invalidated directly in Redis. Psalm signed in again after installation. The original browser's sign-out button remains unverified. Check current session state when resuming.
- The public token is only needed in Phase 3. Rotate previously shared credentials before deployment. The earlier manual scan was limited and Gitleaks was unavailable.

## Key decisions

- Use plain branch names such as `phase-2` and `phase-3`. Commit focused changes using Conventional Commits and push to the phase branch.
- For phase work, run backend tests, the frontend production build and live checks. Give Psalm a commit summary, results and [GitHub comparison](https://github.com/samgwapo-123/DevStats/compare/main...phase-2). Wait for explicit approval after review before merging or pushing phase work to `main`.
- Handoff exception: publish only `HANDOFF.md` and relevant `DevStats-HANDOFF.md` updates directly to `main`. Start from current `origin/main`, verify every outgoing commit and file, and never include unrelated changes. Identify the active branch and distinguish pending work from what is on `main`. Sync the handoff back to the phase branch and resume there. If direct pushes are blocked, use a handoff-only PR.
- Ask before adding dependencies or changing the stack. Leave Psalm's Chrome alone during browser checks.
- Keep all secrets in ignored `backend/.env`; never stage or commit it.
- Use Supabase shared Session pooler (port 5432) with asyncpg and TLS; avoid transaction pooling for this backend.
- Use Upstash TCP `rediss://` with redis-py asyncio and explicit timeouts.
- Keep GitHub access server-side and request read-only GitHub App permissions. Public aggregation must omit private repo details and counts.
- Preserve strict phase order: continue with Phase 2 before public profiles.

## Next 3 tasks

1. Add the GitHub GraphQL client and authenticated `GET /api/me/contributions` using `get_github_client`. Cache for one hour per login and cover errors with mocked responses.
2. Render the contribution heatmap, monthly totals and activity breakdown. Keep restricted counts private.
3. Add `POST /api/me/refresh` with a 60-second per-user Redis lock, refetch and update the timestamp. Verify existing and new flows before review.
