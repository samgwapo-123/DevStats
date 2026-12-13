# DevStats handoff

## Current goal

Complete Phase 1. Part A foundations are in place. GitHub App credentials are now configured locally. Part C has its `users` migration applied and initial auth/session/current-user code in place; behavior verification is still needed. Do not start Phase 2.

## What works

- FastAPI starts with environment-based settings and serves `/api/health`.
- `/api/health` checks PostgreSQL using async SQLAlchemy/asyncpg and Redis using redis-py. Supabase and Upstash both returned `ok` in the latest recorded check; the response did not include credentials.
- Fernet token encryption/decryption helper is implemented.
- GitHub REST client supports ETags, pagination, and rate-limit errors. Pure summary/language aggregation filters private repositories from public results.
- Next.js App Router shell, dashboard placeholder, and `/api/*` rewrite are implemented. Production build succeeded on Next.js 16.5.1.
- Backend test suite: 13 passed. Tests use fixtures and HTTP mocks rather than live GitHub calls.
- `backend/.env` is ignored and untracked. `.env.example` contains variable names only. No credential-pattern matches were found in 8 local commits in the limited manual scan.
- SQLAlchemy `User` model and async sessions, Alembic migration, GitHub OAuth helpers, Redis state/session primitives, login/callback/logout, and `/api/me` routes are implemented. The migration was applied to Supabase; auth behavior has not been verified.

## What's broken or unknown

- OAuth callback behavior has not yet been verified end to end.
- `GITHUB_PUBLIC_TOKEN` is still unset.
- Gitleaks is not installed. The prior manual scan is limited and does not replace a dedicated scanner.
- Health was verified against the current local credentials, but credentials have not been rotated since they were shared in this chat. Rotate before production use.

## Key decisions

- Keep all secrets in ignored `backend/.env`; never stage or commit it.
- Use Supabase shared Session pooler (port 5432) with asyncpg and TLS; avoid transaction pooling for this backend.
- Use Upstash TCP `rediss://` with redis-py asyncio and explicit timeouts.
- Keep GitHub access server-side and request read-only GitHub App permissions. Public aggregation must omit private repo details and counts.
- Preserve strict phase order: finish Part B, then Part C, then Phase 2.

## Next 3 tasks

1. Verify GitHub login/callback, token encryption, Redis session handling, logout, and `/api/me` with mock-backed checks and a local flow.
2. Implement `/api/me/summary`, `/api/me/repos`, and `/api/me/languages` with privacy-safe aggregation and API schemas.
3. Connect the dashboard shell to the completed `/api/me/*` endpoints and verify the Phase 1 flow.
