# DevStats handoff

## Current goal

Complete Phase 1. Part A foundations are in place. Part B is waiting on the GitHub App Client ID and Client Secret; then Part C is database migration, GitHub App auth, sessions, and `/api/me` routes. Do not start Phase 2.

## What works

- FastAPI starts with environment-based settings and serves `/api/health`.
- `/api/health` checks PostgreSQL using async SQLAlchemy/asyncpg and Redis using redis-py. Supabase and Upstash both returned `ok` in the latest recorded check; the response did not include credentials.
- Fernet token encryption/decryption helper is implemented.
- GitHub REST client supports ETags, pagination, and rate-limit errors. Pure summary/language aggregation filters private repositories from public results.
- Next.js App Router shell, dashboard placeholder, and `/api/*` rewrite are implemented. Production build succeeded on Next.js 16.5.1.
- Backend test suite: 13 passed. Tests use fixtures and HTTP mocks rather than live GitHub calls.
- `backend/.env` is ignored and untracked. `.env.example` contains variable names only. No credential-pattern matches were found in 8 local commits in the limited manual scan.

## What's broken or unknown

- GitHub App credentials are not configured, so OAuth, token storage, Redis sessions, and `/api/me` are not implemented yet.
- No SQLAlchemy user model or Alembic migration exists yet.
- `GITHUB_PUBLIC_TOKEN` and `TOKEN_ENCRYPTION_KEY` are still unset.
- Gitleaks is not installed. The prior manual scan is limited and does not replace a dedicated scanner.
- Health was verified against the current local credentials, but credentials have not been rotated since they were shared in this chat. Rotate before production use.

## Key decisions

- Keep all secrets in ignored `backend/.env`; never stage or commit it.
- Use Supabase shared Session pooler (port 5432) with asyncpg and TLS; avoid transaction pooling for this backend.
- Use Upstash TCP `rediss://` with redis-py asyncio and explicit timeouts.
- Keep GitHub access server-side and request read-only GitHub App permissions. Public aggregation must omit private repo details and counts.
- Preserve strict phase order: finish Part B, then Part C, then Phase 2.

## Next 3 tasks

1. Guide Psalm through GitHub App creation using `DevStats-HANDOFF.md` section 3; add Client ID and Client Secret to ignored `backend/.env` and verify configuration without printing values.
2. Implement SQLAlchemy models and Alembic migration for `users`, then GitHub App login/callback, encrypted token storage, Redis state/session handling, logout, and `/api/me` routes with tests.
3. Implement `/api/me/summary`, `/api/me/repos`, `/api/me/languages`, then connect the dashboard shell to those endpoints and verify the completed Phase 1 flow.
