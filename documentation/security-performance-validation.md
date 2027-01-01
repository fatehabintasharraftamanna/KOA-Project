# Security and Performance Validation Status

**Scope:** React/TypeScript frontend, FastAPI routes, PostgreSQL persistence, and Python inference adapter.  
**Status:** Stack migration has been implemented in source; current migration checks have not yet been run.

## Current controls in source

- FastAPI session cookies are HTTP-only and SameSite Lax; secure-cookie behavior is environment-controlled.
- API responses receive anti-sniffing, anti-frame, referrer, permissions, and no-store headers.
- Authenticated routes require the configured local researcher session.
- Uploads require an allowed extension/MIME pair, are limited to 20 MiB at the file read, and are removed from temporary storage after inference.
- Database rows store prediction summaries, not image bytes, upload filenames, or passwords.
- PostgreSQL credentials and account secrets are configured through ignored `.env`; local Compose credentials are development-only.
- Frontend source includes visible labels, status announcements, focus styling, responsive rules, and reduced-motion handling.

## Validation not yet completed

The React production build succeeds, the full Python suite passes (18 tests), and the Playwright/axe sign-in check passes (1 browser test). The authenticated local preview also verifies login, history access/deletion, and failure-state handling with a synthetic upload. Manual screen-reader review, real checkpoint inference, load testing, dependency security review, and PostgreSQL backup/restore validation remain pending.

The app is intended for localhost research use. It is not approved for public network exposure or clinical use. Hosted deployment needs CSRF/Origin protection, shared rate limiting for multiple workers, approved TLS/access policy, secret management, encrypted storage/backups, monitoring, retention, and incident/rollback ownership.

The Windows environment previously had a PyTorch OpenMP DLL import failure. Confirm that the runtime currently imports and that the authorized checkpoint loads on the target system before relying on inference.
