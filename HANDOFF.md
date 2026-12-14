# DevStats handoff

## Current goal

Review Phase 3 on `phase-3`. GitHub merged Phase 2 in PR #2 at `2b114c8`. The one-commit gap between `origin/phase-2` and `origin/main` is the merge itself. Their trees matched on 2026-12-14. Phase 3 started from that merge.

## What works

- Earlier live checks covered GitHub App sign-in, Supabase and Upstash health, repository visibility, calendar data, cache reuse and the refresh cooldown. The database was migrated through `20261213_02`.
- `f984082` adds public summaries, languages, contributions and comparison. `cd1612b` adds search, public profiles, a dashboard share link and comparison.
- 25 backend tests and the Next.js production build passed. Isolated Edge checks with mocked responses passed for mobile search, calendar, comparison, dashboard refresh countdown, sharing, logout redirect and reconnect prompt.
- Local startup uses `..\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --no-access-log` from backend and `npm run dev` from frontend. Check ports 8000 and 3000 first.

## What's broken or unknown

- Phase 3 has no live verification. The public routes need a public-read-only GitHub token and existing Redis configuration. No external settings, secrets or databases were changed this session.
- Calendars with restricted activity are withheld because an annual count cannot be safely subtracted from individual days. Public totals use daily sums. GitHub's reported total can differ.
- Real token renewal, authenticated logout and reconnect still need live confirmation. Rotate previously shared credentials before deployment.

## Key decisions

- Psalm owns all service integrations and credential setup. Keep secrets in ignored `backend/.env`. Never ask for credentials in chat.
- Public requests omit browser credentials, use only `GITHUB_PUBLIC_TOKEN` and cache validated results under lowercase `pub:` keys. Only explicitly public repositories qualify.
- Commit work and handoffs on the phase branch. Leave main unchanged until Psalm approves. Ask before adding dependencies. Leave Chrome alone.

## Next 3 tasks

1. Psalm configures a public-only token in `backend/.env` and verifies the existing service connections.
2. With Psalm's approval, verify the public profile against GitHub, compare two accounts, and confirm signed-in renewal and logout. Record any gaps.
3. Review the Phase 3 diff with Psalm. Wait for explicit merge approval and live verification before starting Phase 4.
