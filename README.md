# DevStats

DevStats shows how a GitHub account changes over time. Sign in to track stars, followers and contributions across the repositories you authorize. Anyone can look up a public profile at `/u/{username}` or compare two developers at `/compare`.

![Dashboard with daily history and contribution activity](docs/dashboard.png)

Both screenshots use sample data.

## Reading the dashboard

- **History** shows up to 365 saved observations. The first successful capture each UTC day wins. Refreshing the dashboard updates the current totals without rewriting that day's history. Missing days have no observations. Use **View daily values** for exact dates.
- **Contributions** plot the sum of GitHub's daily calendar entries over a rolling year. The count can fall as older activity leaves the window. Stars and language totals exclude forked repositories.
- **Print / Save as PDF** opens your browser's print dialog. Choose Save as PDF and review the preview. The report hides repository names and controls. It still includes private totals, so use the public profile link for sharing.
- **Delete account** requires your exact GitHub login. It deletes your DevStats credentials and history, invalidates access on other devices and leaves your GitHub account intact. Revoke the GitHub App separately in GitHub settings if needed. Signing in again creates a new account.

![Public profile with repository statistics and language distribution](docs/public-profile.png)

## Architecture

```mermaid
flowchart LR
  Browser -->|Same-origin requests| Next[Next.js]
  Next -->|/api/*| API[FastAPI]
  API -->|Public token or encrypted user credentials| GH[GitHub REST and GraphQL]
  API -->|OAuth state, sessions and cache| Redis[(Redis)]
  API -->|Users and daily observations| DB[(PostgreSQL)]
  Job[Daily snapshot command] --> GH
  Job --> DB
  Job --> Redis
```

GitHub App sign-in uses single-use OAuth state and an HttpOnly session cookie. FastAPI encrypts user tokens with Fernet before storage and renews expiring credentials under a database lock. Private visibility depends on the repositories authorized during installation.

Signed-in results use per-account, per-login cache keys. Summary and repository data expire after ten minutes. Language and calendar results last an hour. Refresh has a 60-second cooldown. Public endpoints use a dedicated public-read-only credential, explicitly filter repository visibility and cache separately under `pub:`. They withhold calendars when GitHub reports restricted contributions. Public summaries and languages last one hour, calendars six hours.

## Local setup

Tested with Python 3.13 and Node.js 24. Run these PowerShell commands from the repository root on a fresh checkout.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt
if (!(Test-Path backend/.env)) { Copy-Item .env.example backend/.env }
Set-Location frontend
npm ci
```

Set the values in the ignored `backend/.env` file. Keep credentials out of Git and client bundles.

| Setting | Value |
| --- | --- |
| `ENV`, `FRONTEND_URL` | `development` and `http://localhost:3000` |
| `GITHUB_APP_CLIENT_ID`, `GITHUB_APP_CLIENT_SECRET` | GitHub App user authorization credentials. Use read-only metadata and contents access. |
| `OAUTH_REDIRECT_URI` | `http://localhost:3000/api/auth/callback`, matching the GitHub App callback |
| `GITHUB_PUBLIC_TOKEN` | Separate public-read-only token with no private access |
| `DATABASE_URL` | PostgreSQL URL using `postgresql+asyncpg://` and a direct connection or session pooler |
| `REDIS_URL` | TLS Redis URL using `rediss://` |
| `TOKEN_ENCRYPTION_KEY` | Stable Fernet key shared by the API and daily worker |

For a new installation, generate the key locally with `python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"` inside the Python environment. Preserve the existing key for databases that already hold encrypted tokens.

Start the API from a terminal at the repository root after checking the target database. The migration command changes that database.

```powershell
Set-Location backend
..\.venv\Scripts\python.exe -m alembic upgrade head
..\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --no-access-log
```

In the frontend terminal run `npm run dev`. Open [DevStats](http://localhost:3000) or [the API reference](http://localhost:8000/docs). The frontend defaults to the backend on port 8000. Set `API_ORIGIN` in `frontend/.env.local` to change the upstream.

## Checks

From the repository root, run the mocked API tests, render migration SQL offline and build the frontend.

```powershell
Set-Location backend
..\.venv\Scripts\python.exe -m pytest -q
..\.venv\Scripts\python.exe -m alembic upgrade head --sql
Set-Location ../frontend
npm run build
```

For the database rollout, daily schedule, production settings and acceptance tests, follow the [deployment guide](docs/deployment.md).
