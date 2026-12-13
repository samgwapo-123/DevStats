# DevStats handoff

## Current goal

Finish live Phase 1 verification. The dashboard and authentication code are committed. Stay in Phase 1 until the owner completes GitHub authorization.

## What works

- Alembic applied the users table and row security through revision `20261213_02` on Supabase.
- The GitHub App credentials and Fernet key load from ignored `backend/.env`.
- All 14 backend tests passed. The mocked dashboard flow covers browser-bound state, encrypted credentials, session cookies, account data, repository cache reuse, language aggregation and logout.
- The Next.js production build passed with TypeScript. The dashboard uses relative API requests and offers GitHub repository selection when access is partial or missing.
- Local checks through Next.js returned 200 for both pages, 401 for signed-out `/api/me`, and 302 to GitHub with an OAuth cookie for `/api/auth/login`. The check stopped before consent.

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

1. Sign in through http://localhost:3000 and confirm GitHub returns to /dashboard with the expected account.
2. Check the repository selection, public and private counts, language chart and sign-out with real data.
3. Resolve any discrepancies and record the live results before moving to Phase 2.
