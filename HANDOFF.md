# DevStats handoff

## Current goal

Finish owner rollout of Phase 4, the final planned phase. GitHub merged Phase 3 in PR #3 at `4f5eb90`. The `phase-4` branch starts there. Phase 4 has not been deployed or merged.

## What works

- Phase 3 passed live public profile, Redis cache, comparison, calendar, language and repository checks before merge.
- `1b07db4` adds private snapshot routes, a daily worker, migration `20261214_03` and confirmed DevStats account deletion. `4c290c2` adds history charts and a table, print styles and account controls.
- 29 backend tests and the production build passed. Offline SQL included the unique daily constraint, cascade deletion and row-level security. Isolated Edge checks with fixtures covered mobile and desktop layouts, history, cancellation, incorrect confirmation, simulated deletion, refresh cooldown, sign-out and reconnect. A sample report rendered on one A4 page without repository names or account controls.

## What's broken or unknown

- No hosted migration or scheduled run was performed. History requires the new table. Live account deletion, multi-device behavior, token rotation and production callbacks need staging verification. No real account was removed.
- Before deployment, rotate previously shared secrets and preserve the existing encryption key unless stored tokens are re-encrypted. Review provider logs for sensitive values.
- Local Next.js generated files `frontend/next-env.d.ts` and `frontend/AGENTS.md` predate Phase 4 and were left outside its commits.

## Key decisions

- The dashboard and the daily command share one capture per user per UTC day. No backfill. Refresh updates current stats independently of the daily record.
- Psalm chose browser Print / Save as PDF without new dependencies. Reports contain private totals. Public sharing uses the separate profile page.
- Psalm handles credentials, GitHub App settings, Redis, Supabase, scheduled jobs and deployment. Keep secrets in ignored `backend/.env`. Keep work on the phase branch until explicitly approved. Leave Chrome alone.

## Next 3 tasks

1. Follow [the rollout guide](docs/deployment.md) to back up staging and apply the migration. Confirm revision `20261214_03`.
2. Configure the staging services and daily command. Use disposable accounts to verify isolation, same-day retries, next-day history, print output and deletion.
3. Review the branch and staging results with Psalm before merging. Psalm then deploys and verifies the production callback and daily schedule.
