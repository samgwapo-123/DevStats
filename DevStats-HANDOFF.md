# DevStats — Project Handoff

> Read this file first. It explains what DevStats is, how it is built, and the order to build it in.
> Status: **Phase 1 in progress.** See the "Current status" section (bottom) for the latest state.

---

## 1. What DevStats is

DevStats is a web app that turns a developer's GitHub activity into a clear analytics dashboard.

It has **two ways in**:

1. **Sign in with GitHub (main path).** The user connects their GitHub account and sees *their own* full dashboard, including private repos and private contributions they allow, history over time, and PDF export. A **Refresh** button pulls the latest data from GitHub.
2. **Public profile page (`/u/{username}`).** Anyone, without logging in, can view the *public* stats of any GitHub user. This lets recruiters see a working demo (e.g. `/u/samgwapo-123`) and lets users share their profile link.

Dashboard content:
- profile overview (followers, repos, account age)
- repository stats (stars, forks, most popular, recently active)
- language distribution
- contribution calendar and monthly trend
- later: history charts, profile comparison, PDF report

**Purpose:** portfolio and learning project. It should demonstrate OAuth (via a GitHub App), secure token handling, external API integration, rate limits, caching, async HTTP, data aggregation, database design, and full-stack architecture. A clear README explaining design decisions matters as much as features.

**Owner:** Psalm (GitHub: `samgwapo-123`), CS student. Prefers paste-ready code in chat replies.

---

## 2. Tech stack

| Layer | Tech | Responsibility |
|---|---|---|
| Frontend | Next.js (App Router) + TypeScript + Tailwind CSS + Recharts | Pages, dashboard, charts |
| Backend | Python + FastAPI + httpx (async) + Pydantic | Auth, GitHub API calls, aggregation |
| Database | PostgreSQL on **Supabase** (hosted) + SQLAlchemy 2.0 async (asyncpg) + Alembic | Users, encrypted tokens, snapshots |
| Cache / sessions | Redis on **Upstash** (hosted) via redis-py asyncio | API cache, ETags, sessions, OAuth state |
| Auth | **GitHub App** (user authorization), tokens encrypted with Fernet (`cryptography`) | Read-only access to the user's GitHub data |

**No Docker.** Postgres and Redis are hosted (free tiers) and used for both development and production. Docker can be added later as an optional learning step.

Hosting later: Vercel (frontend), Render or Fly.io (backend). Supabase and Upstash stay as they are.

### Hard rules
- The frontend **never** calls GitHub directly and **never** sees a GitHub token. All GitHub access goes through FastAPI.
- The **public page and compare** use only the server's public token and only public data. User tokens are never used for public pages.
- **Private data never leaks**: private repo names, counts, or contributions must never appear on `/u/{username}`, in compare, or in cache keys that public routes read.

---

## 3. Authentication design (GitHub App)

### Why a GitHub App and not a classic OAuth App
A classic OAuth App needs the `repo` scope to read private repos, and that scope also grants **write** access. A GitHub App can request **read-only** permissions, so the consent screen is less scary and the app is safer.

### GitHub App setup (GitHub → Settings → Developer settings → GitHub Apps → New)
- Homepage URL: `http://localhost:3000`
- Callback URL: `http://localhost:3000/api/auth/callback`
- Keep **"Expire user authorization tokens"** enabled (access tokens last ~8 hours, refresh tokens ~6 months).
- Enable **"Request user authorization (OAuth) during installation"**.
- Webhook: disabled (not needed).
- Repository permissions: **Metadata: Read** (required), **Contents: Read** (for commit data).
- Account permissions: none required (optionally Email addresses: Read).
- Where can it be installed: Any account.

**Important:** a GitHub App user token can see private repos **only where the app is installed**. Public data works without installation. The UI should explain this and link to the app's install page ("Include private repos → choose which repos DevStats can read").

### Login flow
1. User clicks **Sign in with GitHub** → frontend goes to `GET /api/auth/login`.
2. Backend creates a random `state`, stores it in Redis (`oauth:state:{state}`, TTL 10 min), and redirects to:
   `https://github.com/login/oauth/authorize?client_id=...&redirect_uri=...&state=...`
3. GitHub redirects back to `GET /api/auth/callback?code=...&state=...`.
4. Backend verifies and deletes `state` (CSRF protection), then exchanges `code` at `POST https://github.com/login/oauth/access_token` (send `Accept: application/json`). Response includes `access_token`, `expires_in`, `refresh_token`, `refresh_token_expires_in`.
5. Backend calls `GET /user` with the token, upserts the user by `github_id`, stores both tokens **encrypted**, plus expiry times.
6. Backend creates a session: random id → Redis `session:{id}` = user id, TTL 7 days. Sets cookie `dp_session` (**HttpOnly, SameSite=Lax, Secure in production**).
7. Redirect to `/dashboard`.

### Token refresh
Before any GitHub call for a logged-in user: if the access token expires within 5 minutes, refresh it via `POST https://github.com/login/oauth/access_token` with `grant_type=refresh_token`, then store the new pair. If refresh fails (revoked or expired), mark the user `needs_reauth = true` and return `401 reauth_required`; the UI shows "Reconnect GitHub".

### Logout / disconnect
- `POST /api/auth/logout`: delete the session from Redis, clear the cookie.
- "Disconnect account" (settings): delete stored tokens. Tell the user they can also revoke access in their GitHub settings.

### Same-origin setup (important for cookies)
Use **Next.js rewrites** so the browser only talks to the frontend origin, and `/api/*` is proxied to FastAPI. Cookies are then first-party in both dev and production.

```js
// frontend/next.config.js
module.exports = {
  async rewrites() {
    return [{ source: "/api/:path*", destination: `${process.env.API_ORIGIN}/api/:path*` }];
  },
};
```

---

## 4. Folder structure

```
devstats/
├── DevStats-HANDOFF.md        # this file
├── README.md                  # public README (written near the end)
├── .env.example
├── frontend/                  # Next.js app
│   ├── next.config.js         # /api rewrites to FastAPI
│   ├── app/
│   │   ├── page.tsx           # landing: "Sign in with GitHub" + public username search
│   │   ├── dashboard/page.tsx # logged-in user's own dashboard
│   │   ├── u/[username]/page.tsx   # public profile page
│   │   └── compare/page.tsx   # compare two public profiles
│   ├── components/            # charts, cards, search bar, refresh button
│   └── lib/api.ts             # typed fetch wrappers (relative /api/... URLs)
└── backend/
    ├── app/
    │   ├── main.py            # FastAPI app, routers
    │   ├── config.py          # pydantic-settings, env vars
    │   ├── auth/
    │   │   ├── github_oauth.py   # authorize URL, code exchange, token refresh
    │   │   ├── sessions.py       # Redis sessions, current_user dependency
    │   │   └── crypto.py         # Fernet encrypt/decrypt for tokens
    │   ├── github/
    │   │   ├── client.py      # httpx client: token, pagination, ETags, rate limits
    │   │   ├── rest.py        # REST endpoint wrappers
    │   │   └── graphql.py     # GraphQL queries (contributions)
    │   ├── services/          # aggregation logic (pure functions), shared by /me and /public
    │   ├── routers/           # auth.py, me.py, public.py, compare.py
    │   ├── schemas/           # Pydantic response models
    │   ├── db/                # SQLAlchemy models, session
    │   ├── jobs/              # snapshot job (phase 4)
    │   └── cache.py           # Redis helpers
    ├── alembic/
    ├── tests/
    └── requirements.txt
```

---

## 5. Environment variables

```
# backend/.env
ENV=development
FRONTEND_URL=http://localhost:3000

GITHUB_APP_CLIENT_ID=
GITHUB_APP_CLIENT_SECRET=
OAUTH_REDIRECT_URI=http://localhost:3000/api/auth/callback
GITHUB_PUBLIC_TOKEN=         # personal access token, public read only; used for /u/{username} and compare

DATABASE_URL=postgresql+asyncpg://postgres:<password>@<supabase-host>:5432/postgres
REDIS_URL=rediss://default:<password>@<upstash-host>:6379

TOKEN_ENCRYPTION_KEY=        # generate: python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"

# frontend/.env.local
API_ORIGIN=http://localhost:8000
```

Never commit `.env` files. Keep `.env.example` up to date (names only, no values).

### Supabase notes
- Use the **direct connection** or **session pooler** connection string for asyncpg.
- If using the **transaction pooler** (port 6543), asyncpg's prepared statements break: pass `connect_args={"statement_cache_size": 0}` to `create_async_engine`.
- Run Alembic migrations against Supabase; don't create tables by hand in the dashboard.
- Supabase Auth is **not** used. Auth is handled by FastAPI + the GitHub App.

### Upstash notes
- Use the `rediss://` (TLS) URL with redis-py asyncio.

---

## 6. GitHub API — important facts

- **Rate limits:** each logged-in user's token has its own 5,000 requests/hour. The server's `GITHUB_PUBLIC_TOKEN` (used for public pages) also has 5,000/hour, shared by all public visitors, so public pages must be cached aggressively.
- Read `X-RateLimit-Remaining` / `X-RateLimit-Reset` on every response. If low, serve cached data and return `rate_limited` instead of failing silently.
- **Conditional requests:** store each response's `ETag` and send `If-None-Match`. `304 Not Modified` does not count against the rate limit for authenticated requests.
- **Pagination:** `per_page=100`, follow the `Link` header until there is no `rel="next"`.
- **"Latest data" is pull-based:** data is fetched on visit or Refresh. Real-time webhooks are out of scope.

Endpoints:
- Logged-in user: `GET /user`, `GET /user/repos?affiliation=owner&visibility=all&per_page=100&sort=pushed` (includes private repos where the app is installed)
- Public: `GET /users/{username}`, `GET /users/{username}/repos?per_page=100&sort=pushed`
- Both: `GET /repos/{owner}/{repo}/languages`, `GET /repos/{owner}/{repo}/commits` (use sparingly)

**Contribution calendar is GraphQL-only** (`POST https://api.github.com/graphql`):

```graphql
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      totalCommitContributions
      restrictedContributionsCount
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
```

- `restrictedContributionsCount` = private contributions. Show it on `/dashboard` only, never on the public page.
- `/repos/{owner}/{repo}/stats/*` may return **202 Accepted** while computing. Retry with backoff (3 tries, 2s apart), then return `not_ready`.
- `/languages` returns **bytes per language**, not file counts.

---

## 7. Data processing rules

The backend returns clean, dashboard-ready data, never raw GitHub responses. Aggregation functions in `services/` are **pure functions** shared by `/me` and `/public` routes, so they are easy to unit test.

- **Forks:** excluded from stars, languages, and activity by default.
- **Visibility:** `/me` responses include a `visibility` field per repo and separate public/private totals. `/public` responses contain public repos only.
- **Languages:** (1) total bytes per language across non-fork repos, (2) count of repos per primary language. Top 8 + "Other".
- **Totals:** stars and forks summed across non-fork repos; top 5 repos by stars.
- **Activity:** active (pushed ≤ 30 days), recent (≤ 6 months), stale (older).
- **Monthly trend:** sum calendar days per month. Label it "contributions", not "commits" (includes PRs, issues, reviews).

Example `GET /api/me/summary`:

```json
{
  "login": "samgwapo-123",
  "name": "Psalm Racaza",
  "avatar_url": "https://...",
  "followers": 25,
  "account_created": "2023-06-01",
  "repos": { "public": 18, "private": 7, "non_fork": 22 },
  "totals": { "stars": 40, "forks": 6 },
  "top_repos": [{ "name": "CangChum", "stars": 12, "forks": 2, "language": "JavaScript", "visibility": "public" }],
  "activity": { "active": 4, "recent": 9, "stale": 9 },
  "private_access": "installed",
  "fetched_at": "2026-12-11T08:00:00Z",
  "cached": false
}
```

`private_access` is `"installed"`, `"partial"`, or `"not_installed"`, so the UI can prompt the user to install the app for private repos.

---

## 8. Backend API (DevStats's own endpoints)

All paths are under `/api` and reached through the Next.js rewrite.

| Method | Path | Auth | Phase | Description |
|---|---|---|---|---|
| GET | `/api/health` | — | 1 | Health check + public token rate-limit remaining |
| GET | `/api/auth/login` | — | 1 | Redirect to GitHub authorization |
| GET | `/api/auth/callback` | — | 1 | Handle GitHub redirect, create session |
| POST | `/api/auth/logout` | session | 1 | End session |
| GET | `/api/me` | session | 1 | Current user basics (or 401) |
| GET | `/api/me/summary` | session | 1 | Own profile + totals + top repos + activity |
| GET | `/api/me/repos` | session | 1 | Own repo list (public + private) |
| GET | `/api/me/languages` | session | 1 | Own language distribution |
| GET | `/api/me/contributions` | session | 2 | Calendar + monthly trend (incl. private count) |
| POST | `/api/me/refresh` | session | 2 | Bypass cache and refetch (max once per 60s) |
| GET | `/api/public/{username}/summary` | — | 3 | Public profile stats |
| GET | `/api/public/{username}/languages` | — | 3 | Public language distribution |
| GET | `/api/public/{username}/contributions` | — | 3 | Public contribution calendar |
| GET | `/api/compare?a={u1}&b={u2}` | — | 3 | Side-by-side public summaries |
| GET | `/api/me/snapshots` | session | 4 | Own history series |
| GET | `/api/me/report.pdf` | session | 4 | Own PDF report |
| DELETE | `/api/me/account` | session | 4 | Delete user, tokens, snapshots |

Error format:
```json
{ "error": { "code": "user_not_found", "message": "GitHub user 'xyz' does not exist." } }
```
Codes: `unauthenticated` (401), `reauth_required` (401), `user_not_found` (404), `rate_limited` (429), `refresh_too_soon` (429), `github_unavailable` (502), `not_ready` (202).

---

## 9. Caching and sessions (Redis)

| Key | TTL | Content |
|---|---|---|
| `session:{session_id}` | 7 days | user id |
| `oauth:state:{state}` | 10 min | login CSRF state |
| `me:{user_id}:summary` | 10 min | aggregated own summary |
| `me:{user_id}:contrib` | 1 hour | own contributions |
| `me:{user_id}:refresh_lock` | 60 s | refresh rate limit |
| `pub:{login}:summary` | 1 hour | public summary |
| `pub:{login}:contrib` | 6 hours | public contributions |
| `etag:{token_kind}:{user_id_or_public}:{url}` | 24 hours | ETag + cached body |

- Lowercase `login` in keys (GitHub usernames are case-insensitive).
- `me:*` and `pub:*` are **separate**: public routes must never read `me:*` keys.
- Refresh deletes the user's `me:*` keys, then refetches (ETags still keep it cheap).

---

## 10. Database schema

```sql
CREATE TABLE users (
  id                        SERIAL PRIMARY KEY,
  github_id                 BIGINT UNIQUE NOT NULL,
  login                     TEXT NOT NULL,
  name                      TEXT,
  avatar_url                TEXT,
  access_token_enc          TEXT,           -- Fernet-encrypted
  access_token_expires_at   TIMESTAMPTZ,
  refresh_token_enc         TEXT,           -- Fernet-encrypted
  refresh_token_expires_at  TIMESTAMPTZ,
  needs_reauth              BOOLEAN NOT NULL DEFAULT false,
  created_at                TIMESTAMPTZ NOT NULL DEFAULT now(),
  last_login_at             TIMESTAMPTZ,
  last_snapshot_at          TIMESTAMPTZ
);

CREATE TABLE snapshots (
  id                    SERIAL PRIMARY KEY,
  user_id               INT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  taken_at              TIMESTAMPTZ NOT NULL DEFAULT now(),
  followers             INT NOT NULL,
  public_repos          INT NOT NULL,
  private_repos         INT NOT NULL,
  total_stars           INT NOT NULL,
  total_forks           INT NOT NULL,
  contributions_year    INT,
  private_contributions INT,
  languages             JSONB NOT NULL   -- {"Python": 120034, "TypeScript": 88000}
);

CREATE INDEX idx_snapshots_user_time ON snapshots (user_id, taken_at DESC);
```

- `github_id` is the stable identity (logins can be renamed); update `login` on every sign-in.
- Snapshots are **private** to the user (shown on `/dashboard` only).
- History starts the day the user first signs in; GitHub does not provide past star counts.
- Manage schema with Alembic migrations.

### Snapshot job (phase 4)
Runs daily (APScheduler inside FastAPI, or an external cron calling a protected endpoint). For each user with `needs_reauth = false`: refresh the token if needed, fetch data, aggregate, insert a snapshot, update `last_snapshot_at`. Process users one at a time with small delays; never crash the whole job because one user fails.

---

## 11. Build phases

Build strictly in order. Each phase must be deployable and working before starting the next.

### Phase 1 — Foundations + login + own stats (MVP)
- [x] Create Supabase project and Upstash Redis database; fill `.env`
- [x] FastAPI skeleton, config, `/api/health`
- [x] SQLAlchemy + Alembic, `users` table migration
- [x] Create GitHub App (section 3) and store client id/secret
- [x] Auth: login, callback (state check, code exchange), encrypted token storage, Redis sessions, logout, `/api/me`
- [x] GitHub client: token, pagination, ETags, rate-limit handling
- [x] `/api/me/summary`, `/repos`, `/languages` with aggregation in `services/`
- [x] Unit tests for aggregation functions and token encryption (pytest, JSON fixtures, no live API)
- [x] Next.js: rewrites, landing page with Sign in button, `/dashboard` with profile card, totals, top repos, language chart
- [x] UI states: loading, logged out, reauth required, "install app to include private repos"

### Phase 2 — Activity + freshness (implemented on phase-2, pending review)
- [x] Token refresh logic + `needs_reauth` handling
- [x] GraphQL client + `/api/me/contributions`
- [x] Contribution heatmap, monthly trend chart, activity breakdown
- [x] Refresh button + `/api/me/refresh` with 60s lock; show "Last updated" time

### Phase 3 — Public profiles + compare
- [ ] `GITHUB_PUBLIC_TOKEN` client, `/api/public/*` routes reusing `services/`
- [ ] `/u/[username]` page (public data only) + username search on landing page
- [ ] "Share my profile" link on dashboard
- [ ] `/api/compare` + compare page
- [ ] Tests that public responses never include private data

### Phase 4 — History, export, deploy
- [ ] `snapshots` migration + daily snapshot job
- [ ] History charts (stars, followers, contributions over time)
- [ ] PDF export: print-styled report page captured with Playwright
- [ ] Account deletion endpoint
- [ ] Deploy (Vercel + Render/Fly), update GitHub App URLs to production
- [ ] Public README: screenshots, architecture diagram, auth and caching explanation

### Stretch ideas (only after phase 4)
- Repo health check: flags missing README, license, tests, CI, and stale repos
- Org/team mode: combined analytics for a GitHub org or a list of users (e.g. hackathon team or student org)

---

## 12. Security checklist

- [ ] GitHub tokens encrypted at rest; never logged, never sent to the frontend
- [ ] OAuth `state` verified and single-use
- [ ] Session cookie HttpOnly, SameSite=Lax, Secure in production
- [ ] Private data only on `/me` routes; tests prove public routes exclude it
- [ ] Minimal GitHub App permissions (read-only)
- [ ] Users can log out, disconnect, and delete their account
- [ ] Secrets only in environment variables

---

## 13. Conventions

- Backend: type hints everywhere, Pydantic models for every response, async throughout, `ruff` for linting.
- Frontend: strict TypeScript, typed API wrappers in `lib/api.ts`, relative `/api/...` URLs only.
- Tests never hit the live GitHub API; use saved JSON fixtures.
- Small, focused commits with clear messages.
- Use Conventional Commits and push each phase to a plain branch name such as `phase-2` or `phase-3`. Run backend tests, the frontend production build and live checks of new and existing flows. Share a commit summary and results with Psalm. Wait for his explicit instruction after review before merging or pushing phase work to `main`.
- Publish project handoffs directly to `main` after checking that every outgoing commit touches only `HANDOFF.md` or `DevStats-HANDOFF.md`. Label unmerged work by branch. Sync the handoff back to the active phase branch. Use a handoff-only PR if branch protection requires it.
- Record non-obvious decisions in code comments or in this file.

---

## Division of work

**The agent does ALL coding and file edits**, including writing values into `.env`, wiring up the integrations, migrations, configs, tests, and fixes. The owner (Psalm) writes no code.

**The owner only does the website parts:** creating accounts and projects on Supabase, Upstash, and GitHub, and copying the keys they show. The agent must GUIDE him through each of these.

When a task needs an external account or key, the agent must stop and give a short guide:
1. What the service is and why DevStats needs it (2-3 sentences).
2. Exact steps: which site, where to click, what settings to choose, which values to copy.
3. What to give the agent (e.g. "paste the connection string here") and which `.env` variable it goes into.
4. After the agent adds it, the agent runs a check itself (e.g. `/api/health`) and reports whether it works.

Rules:
- Wait for the owner to confirm before moving on to anything that depends on the key.
- `.env` must stay in `.gitignore`. Maintain `.env.example` with names only, no values.
- Keep working on code that does NOT depend on the pending setup, so the owner is never blocked.
- If setup fails, help troubleshoot from the owner's error messages.

## 14. Notes for the AI assistant

- The owner is learning. When implementing something new (OAuth flow, token refresh, encryption, ETags, async, Alembic), briefly explain **why** it works that way, not just the code.
- Give **complete, paste-ready code** for each file you change, with the file path at the top. No zip files.
- Work on **one phase at a time**. Do not jump ahead.
- Ask before adding a new dependency or changing the stack.
- Never weaken the hard rules in section 2 or the security checklist in section 12.
- After finishing a task, update **Current status** below.

---

## 15. Current status

- Phase 1 completed on 2026-12-13 for the signed-in account's public and private repositories. Supabase and Upstash are healthy. The previous build passed with 14 backend tests.
- Live OAuth, token encryption and repository totals were checked. The owner session was ended server-side and the signed-out prompt was confirmed separately.
- After installation and a new login, the dashboard matched GitHub for repository IDs, visibility, totals and language bytes. The original browser's logout button was not exercised.
- On `phase-2` only, token renewal, contributions, activity charts and rate-limited refresh are implemented. 22 backend tests and the production build passed. Live checks confirmed calendar data, cache reuse and cooldown. Rotation was mocked. GitHub's total can differ from daily sums, so the UI labels both.
- Psalm requested the Phase 2 push to main, then interrupted the turn during pre-merge checks. The features remain on `phase-2`. See `HANDOFF.md` for the remaining UI checks and merge steps.
