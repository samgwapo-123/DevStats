# Phase 4 rollout

These steps are for the service owner. Use a staging database, separate Redis instance and disposable test identity first. Keep production secrets in the hosting provider's secret settings.

## 1. Prepare the database

From `backend` with the intended database URL and Python environment, check the current revision and review the SQL. The first command connects to the configured database.

```sh
python -m alembic current
python -m alembic upgrade 20261213_02:20261214_03 --sql
```

Back up the database before applying changes. For an existing Phase 3 installation, expect `20261213_02`. For a new installation the full upgrade includes the earlier user migrations.

```sh
python -m alembic upgrade head
python -m alembic current
```

Confirm `20261214_03`. The new table has row-level security and no browser policies. The backend database role must be able to read and write it. Verify the application role in staging. The unique index on account and day prevents duplicate observations. Deleting a user cascades to that user's history.

## 2. Configure the services

| Service | Working directory | Install or build | Run |
| --- | --- | --- | --- |
| FastAPI web service | `backend` | `python -m pip install -r requirements.txt` | `python -m uvicorn app.main:app --host 0.0.0.0 --port "$PORT" --no-access-log` |
| Next.js frontend | `frontend` | `npm ci` then `npm run build` | Next.js hosting or `npm start` |
| Scheduled command | `backend` | Same Python dependencies as the API | `python -m app.jobs.snapshots` |

- Configure the API and scheduled command using the backend settings in the [README](../README.md). Set `ENV=production`, use HTTPS, and set `FRONTEND_URL` to the exact frontend origin, including any nonstandard port. Account deletion checks this origin.
- Set `OAUTH_REDIRECT_URI` and the GitHub App callback to the frontend origin followed by `/api/auth/callback`. Use the frontend origin as the app homepage. Check the installation link in the dashboard if using a different GitHub App.
- Set frontend `API_ORIGIN` to the HTTPS backend origin before building. Rebuild after changing it. Keep provider tokens and the encryption key on the backend.
- Run the scheduled command once daily, for example at `15 0 * * *` UTC. This is a process command with no public trigger URL. The worker visits eligible accounts sequentially and continues after individual failures. A nonzero exit warrants investigation. Retrying on the same UTC day skips completed accounts.

## 3. Verify before release

1. Visit `/api/health` through the frontend and confirm Redis and database health. Separately load a public profile and comparison while signed out to verify the public token.
2. Sign in with the staging account. Verify the dashboard and one observation in `GET /api/me/snapshots`. Run the worker twice and confirm a single observation for the day. After the next UTC day, check the new point and exact values in the table.
3. Check that signed-out history requests return 401. Sign in as another test account and verify history is isolated. Print a report and check the preview for totals, dates, and omitted repository names.
4. Only on a disposable account, try an incorrect confirmation, cancel, then complete deletion. Check that its user and snapshot rows are gone and another session loses access. Confirm the second account is unchanged.
5. Verify login, logout, renewal, sharing and refresh cooldown before switching production traffic. Monitor job exits and GitHub rate limits.

## Recovery

Pause the scheduled command and roll back the application to the previous release if needed. The additive table can remain in place. Downgrading the migration drops all saved history. Preserve a backup before considering that operation.
