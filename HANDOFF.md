# DevStats handoff

## Current goal

Phase 1 is complete for the signed-in dashboard, including private repositories. Phase 2 is next.

## What works

- Alembic applied the users table and row security through revision `20261213_02` on Supabase.
- The GitHub App credentials and Fernet key load from ignored `backend/.env`.
- All 14 backend tests passed. The mocked dashboard flow covers browser-bound state, encrypted credentials, session cookies, account data, repository cache reuse, language aggregation and logout.
- The Next.js production build passed with TypeScript. The dashboard uses relative API requests and offers GitHub repository selection when access is partial or missing.
- Local checks through Next.js returned 200 for both pages, 401 for signed-out `/api/me`, and 302 to GitHub with an OAuth cookie for `/api/auth/login`. The owner subsequently completed consent.

- Live checks on 2026-12-13 confirmed login, readable encrypted token pairs and dashboard caches. All 15 public repository IDs, followers, stars, forks, primary languages and language bytes matched GitHub. Activity buckets matched the cached push dates.
- The owner session was invalidated directly in Redis. A separate signed-out browser showed the login prompt. The authenticated logout endpoint has mock coverage only.

- After installation and a fresh login, GitHub confirmed all-repository access with read-only Metadata and Contents. The signed-in dashboard matched live repository IDs, visibility, counts, stars, forks and language bytes across public and private repositories.

## What's broken or unknown

- `GITHUB_PUBLIC_TOKEN` is still unset.
- Gitleaks is not installed. The prior manual scan is limited and does not replace a dedicated scanner.
- Health was verified against the current local credentials, but credentials have not been rotated since they were shared in this chat. Rotate before production use.

## Key decisions

- Keep the working MVP on `main`. Develop and push each later phase on its own branch, starting with `codex/phase-2`. Merge into `main` only after the backend tests, frontend production build, and live checks for the phase and existing MVP flows pass.
- Keep all secrets in ignored `backend/.env`; never stage or commit it.
- Use Supabase shared Session pooler (port 5432) with asyncpg and TLS; avoid transaction pooling for this backend.
- Use Upstash TCP `rediss://` with redis-py asyncio and explicit timeouts.
- Keep GitHub access server-side and request read-only GitHub App permissions. Public aggregation must omit private repo details and counts.
- Preserve strict phase order: continue with Phase 2 before public profiles.

## Next 3 tasks

1. Implement token refresh and handle revoked authorization.
2. Add the contributions endpoint and calendar with monthly totals.
3. Add the refresh lock, update action and activity breakdown.
