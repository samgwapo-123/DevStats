# DevStats

[Open DevStats](https://devstats-app.vercel.app) · [View a public profile](https://devstats-app.vercel.app/u/samgwapo-123) · [Compare two developers](https://devstats-app.vercel.app/compare?a=samgwapo-123&b=octocat)

DevStats helps you answer two questions about your GitHub account. How have your stars, followers and contributions changed over time? What can someone looking at your public work see?

Sign in with GitHub to track your own account, including private repositories you authorize. Anyone can explore a public profile or compare two developers without signing in.

## Private dashboard

![Sample dashboard showing repository totals, daily history charts and the contribution calendar](docs/dashboard.png)

*Both screenshots in this README use sample data.*

- **History** shows up to 365 saved observations. Opening the dashboard with contribution data triggers a snapshot. The first successful capture each UTC day wins. Refreshing updates current totals without rewriting that day's history. Trends appear after the second recorded day. Use **View daily values** for exact dates.
- **Contributions** plot the sum of GitHub's daily calendar entries over a rolling year. The count can fall as older activity leaves the window. Stars and language totals exclude forked repositories.
- **Print / Save as PDF** opens your browser's print dialog. Choose Save as PDF and review the preview. The report hides repository names and controls. It still includes private totals, so use the public profile link for sharing.
- **Delete account** requires your exact GitHub login. It deletes your DevStats credentials and history, invalidates access on other devices and leaves your GitHub account intact. Revoke the GitHub App separately in GitHub settings if needed. Signing in again creates a new account.

## Public profiles and comparison

Use **Share my profile** to share `/u/{username}`. The public page shows top repositories and language usage. If GitHub reports restricted contributions, DevStats hides the public calendar because GitHub does not provide a daily breakdown of restricted activity.

At `/compare`, enter two usernames to compare followers, public repositories, stars, forks and recent activity. The URL includes both usernames so you can share the comparison.

![Sample public profile with top repositories and a language breakdown](docs/public-profile.png)

## Architecture

| Layer | Implementation |
| --- | --- |
| Web | Next.js App Router, React and TypeScript in [frontend](frontend) |
| API | Python, FastAPI and HTTPX in [backend](backend) |
| GitHub | GitHub App user authorization, REST for repository data and GraphQL for contributions |
| Storage | Supabase PostgreSQL, SQLAlchemy, asyncpg and Alembic migrations |
| Sessions and cache | Upstash Redis |

Two Vercel projects deploy from `main`. The browser calls the frontend's own `/api` paths. [Next.js rewrites](frontend/next.config.js) forward them to FastAPI, which handles GitHub credentials and database access.

```mermaid
flowchart LR
  Browser -->|Same-origin requests| Next[Next.js]
  Next -->|/api/*| API[FastAPI]
  API -->|Public or user access token| GH[GitHub REST and GraphQL]
  API -->|OAuth state, sessions and cache| Redis[(Redis)]
  API -->|Users and daily observations| DB[(PostgreSQL)]
  Job[Daily snapshot command] --> GH
  Job --> DB
  Job --> Redis
```

GitHub App sign-in uses single-use OAuth state and an HttpOnly session cookie. FastAPI encrypts user tokens with Fernet before storage and renews expiring credentials under a database lock. Private visibility depends on the repositories authorized during installation.

Signed-in results use per-account, per-login cache keys. **Refresh** has a 60-second cooldown. Public endpoints use a separate read-only token, filter repositories by visibility and cache results under `pub:`.

| Cached data | Signed in | Public |
| --- | --- | --- |
| Summary | 10 minutes | 1 hour |
| Languages | 1 hour | 1 hour |
| Contribution calendar | 1 hour | 6 hours |

The signed-in repository list is cached for 10 minutes.

## Local setup

The project has been tested with Python 3.13 and Node.js 24. For the full app, use a development PostgreSQL database, a Redis instance, a GitHub App and a separate public-read token. Keep development services separate from production.

### 1. Install dependencies

Run the following in PowerShell from the repository root.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt
if (!(Test-Path backend/.env)) { Copy-Item .env.example backend/.env }
npm --prefix frontend ci
```

### 2. Configure the backend

Fill in the ignored `backend/.env` file using [the template](.env.example). Keep credentials out of Git and client bundles.

| Setting | Value |
| --- | --- |
| `ENV`, `FRONTEND_URL` | `development` and `http://localhost:3000` |
| `GITHUB_APP_CLIENT_ID`, `GITHUB_APP_CLIENT_SECRET` | GitHub App user authorization credentials. Use read-only metadata and contents access. |
| `OAUTH_REDIRECT_URI` | `http://localhost:3000/api/auth/callback`, matching the GitHub App callback |
| `GITHUB_PUBLIC_TOKEN` | Separate public-read-only token with no private access |
| `DATABASE_URL` | PostgreSQL URL using `postgresql+asyncpg://` and a direct connection or session pooler |
| `REDIS_URL` | TLS Redis URL using `rediss://` |
| `TOKEN_ENCRYPTION_KEY` | Stable Fernet key shared by the API and daily worker |

For a new installation, run this locally and copy the result into `TOKEN_ENCRYPTION_KEY`. Preserve the existing key for databases that already hold encrypted tokens.

```powershell
.\.venv\Scripts\python.exe -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

If you register your own GitHub App, set its homepage to `http://localhost:3000` and register the callback above. Replace the installation link in [the dashboard](frontend/app/dashboard/page.tsx) with your app's installation URL before testing private repository access.

### 3. Migrate and start the API

Open a terminal at the repository root. **Check the target database first.** Alembic applies schema changes to the database selected by `DATABASE_URL`.

```powershell
Set-Location backend
..\.venv\Scripts\python.exe -m alembic upgrade head
..\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --no-access-log
```

### 4. Start the frontend

In a second terminal at the repository root, run the following.

```powershell
npm --prefix frontend run dev
```

Open [DevStats](http://localhost:3000) or [the API reference](http://localhost:8000/docs). Check [the proxied health endpoint](http://localhost:3000/api/health) and confirm that both `dependencies.database` and `dependencies.redis` report `ok`. The frontend defaults to port 8000 for the API. To change it, set `API_ORIGIN` in `frontend/.env.local` before starting Next.js.

## Checks

From the repository root, run the backend tests, render migration SQL offline, check TypeScript and build the frontend. Offline migration rendering requires a configured `DATABASE_URL`.

```powershell
Set-Location backend
..\.venv\Scripts\python.exe -m pytest -q
..\.venv\Scripts\python.exe -m alembic upgrade head --sql
Set-Location ../frontend
npm run typecheck
npm run build
```

## Snapshot collection and deployment

The hosted app captures snapshots on dashboard visits. No recurring job is configured. To capture eligible accounts even when they do not visit, run the optional worker from the repository root with the same backend settings. It writes to the configured database, skips accounts already captured that UTC day and does not backfill missed dates.

```powershell
Set-Location backend
..\.venv\Scripts\python.exe -m app.jobs.snapshots
```

See the [deployment guide](docs/deployment.md) for database rollout, optional scheduling, production settings and acceptance tests.
