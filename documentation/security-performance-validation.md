# Security and Performance Validation Status

**Scope:** React/TypeScript frontend, FastAPI routes, PostgreSQL persistence, and Python inference adapter.  
**Status:** Local multi-account changes and targeted checks are complete; model prediction remains blocked by the Windows runtime dependency described below.

## Current controls in source

- FastAPI session cookies are HTTP-only and SameSite Lax; secure-cookie behavior is environment-controlled.
- API responses receive anti-sniffing, anti-frame, referrer, permissions, and no-store headers.
- Authenticated routes use database accounts, signed sessions, session-version checks, and role-specific administrator routes.
- Uploads require an allowed extension/MIME pair, are limited to 20 MiB at the file read, and are removed from temporary storage after inference.
- Database rows store prediction summaries, not image bytes, upload filenames, or passwords.
- PostgreSQL credentials and account secrets are configured through ignored `.env`; local Compose credentials are development-only.
- Frontend source includes visible labels, status announcements, focus styling, responsive rules, and reduced-motion handling.

## Validation not yet completed

The React production build succeeds and the targeted backend/database/UI contract suite passes (10 tests). TypeScript checking passes. Local API use verified registration, account-scoped history, password change, old-password rejection, administrator account creation/deactivation, and disabled-account access denial. Readiness correctly reports the model unavailable because Windows is missing `VCRUNTIME140_THREADS.dll`; real checkpoint prediction and result/PDF flow remain blocked until the Microsoft runtime update completes. Manual screen-reader review, load testing, dependency security review, and PostgreSQL backup/restore validation remain pending.

The app is intended for localhost research use. It is not approved for public network exposure or clinical use. Hosted deployment needs CSRF/Origin protection, shared rate limiting for multiple workers, approved TLS/access policy, secret management, encrypted storage/backups, monitoring, retention, and incident/rollback ownership.

The installed Visual C++ runtime is v14.36, while this PyTorch wheel requires `VCRUNTIME140_THREADS.dll`. The current Microsoft runtime installer is awaiting Windows elevation and has not updated the installed version yet. Recheck `/api/readyz` and run a synthetic smoke inference after the runtime update completes.
