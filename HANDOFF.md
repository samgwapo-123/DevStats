# DevStats handoff

## Current goal

Resume on `phase-2`. Psalm requested “push it to main” after reviewing the summary, then interrupted the turn during pre-merge checks. No feature merge or push to `main` occurred. Before this handoff, GitHub showed `main` at `44fc189` and `phase-2` at `517870a`. This handoff updates documentation only.

## What works

- On 2026-12-13, live sign-in succeeded through Next.js and FastAPI. Supabase and Upstash health checks passed. Alembic applied the users table and row security through `20261213_02`.
- The GitHub App has read-only Metadata and Contents access to all repositories. After installation and a fresh login, repository IDs, visibility, totals and language bytes matched GitHub for public and private repositories. No additional service setup is needed for Phase 2.
- Phase 1 passed 14 tests. On `phase-2`, 22 backend tests and the Next.js production build passed. The tests use mocked GitHub responses. Live checks confirmed signed-out API requests returned 401 and a separate browser showed the sign-in prompt.
- Phase 2 includes token renewal (`df2ce74`), authenticated contributions and refresh API (`d728aa7`), and dashboard charts and refresh controls (`e12a81f`). These features are on `phase-2` only.
- To resume locally, check ports 8000 and 3000 first. If stopped, run `..\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --no-access-log` from `backend` and `npm run dev` from `frontend` in separate PowerShell terminals. Open `http://localhost:3000`.
- Live Phase 2 handler checks confirmed a 365-day calendar, Redis cache reuse, matching repository counts and a 429 response to an immediate repeat refresh. Signed-out requests to both new routes returned 401. GraphQL errors and cross-year aggregation have mock coverage.

## What's broken or unknown

- GitHub's reported total differed from the sum of the returned daily entries. Both charts use the daily entries. The UI separately labels the reported total when different. The reason for the discrepancy is unknown.
- The signed-in Phase 2 UI still needs a browser review. The live data check used backend handlers.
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

1. Fetch both branches and check whether GitHub has already merged the three feature commits. Review any changes since `517870a` before resuming the interrupted push.
2. Check the signed-in charts, refresh countdown, logout and reconnect outside Chrome. Record remaining gaps. If the approved changes are still pending, resume the Phase 2 merge and verify the remote result.
3. Once Phase 2 is on `main`, create `phase-3` from updated main for the separate public-only GitHub integration.
