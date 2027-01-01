# Monitoring and Maintenance

**Scope:** local, single-researcher research application. No managed hosted monitoring is configured.

## Probes and current monitoring

- `GET /api/healthz` returns `{"status":"ok"}` when FastAPI responds.
- `GET /api/readyz` checks PostgreSQL query access and checkpoint path availability. It returns `503` and marks unavailable components if a check fails. It does not load the model or validate prediction quality.
- API errors are written to the local process log with generic browser responses. Do not send filenames, image data, credentials, cookies, or prediction payloads to telemetry.

With the local app running:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/api/healthz
Invoke-RestMethod http://127.0.0.1:8000/api/readyz
```

Expected readiness: `status : ready` and both database/model checks `ok`. A healthy response is not a security audit, model validation, or clinical readiness signal.

No periodic probe, alert, dashboard, external telemetry, disk alert, or certificate monitor is configured. For an approved host, wire the public liveness/readiness routes to the host's probe system and add reviewed, redacted service/error/disk monitoring.

## Create and verify a PostgreSQL backup

Install PostgreSQL client tools (`pg_dump` and `pg_restore`) matching the server's major version. With `DATABASE_URL` configured in `.env`, run:

```powershell
.\.venv\Scripts\python.exe scripts\backup_postgres_db.py
```

To choose a filename:

```powershell
.\.venv\Scripts\python.exe scripts\backup_postgres_db.py --filename before-maintenance.dump
```

The script creates a PostgreSQL custom-format archive under the Git-ignored `db-backups/` directory and verifies its table of contents with `pg_restore --list`. It refuses to overwrite an existing file and removes incomplete output after a failed dump. The archive is not encrypted by the script; store it on protected, encrypted storage and follow an approved retention policy.

If history exists in the old local `instance/koa_history.sqlite3`, back it up before migration and then, with PostgreSQL available and `DATABASE_URL` configured, run:

```powershell
.\.venv\Scripts\python.exe scripts\migrate_sqlite_history_to_postgres.py
```

The importer reads SQLite in read-only mode and refuses the whole import if any batch ID already exists in PostgreSQL. It does not delete or modify the SQLite source. Keep the source and backup until the imported record counts and history have been checked.

Restore only after stopping the app and preserving the current database. A typical restore into a fresh database is:

```powershell
createdb --host 127.0.0.1 --username koa koa_history_restore
pg_restore --host 127.0.0.1 --username koa --dbname koa_history_restore --no-owner .\db-backups\before-maintenance.dump
```

Verify restored history and ownership before switching `DATABASE_URL`. Do not overwrite the only live database or delete the original backup until recovery is checked.

## Updates and routine maintenance

1. Review the Git revision, dependency changes, and Alembic migration.
2. Create and archive-check a PostgreSQL backup.
3. Apply code and migration updates in a separate branch/environment first.
4. Run pytest, frontend production build, Playwright/axe checks, and local route checks after dependencies are installed.
5. Verify `/api/healthz`, `/api/readyz`, sign-in, history read/delete, upload rejection, and a safe authorized real-model prediction.
6. Keep the prior working revision and test database restore before removing recovery copies.

Upgrade the model stack cautiously: check platform-specific PyTorch/torchvision wheels and checkpoint compatibility. The Windows runtime has previously failed to import PyTorch due to a missing OpenMP DLL; verify the current environment before relying on real inference.

## Bug and feature workflow

For bugs, capture the app revision, Python/Node/dependency versions, operating system, safe reproduction steps, expected/actual behavior, and redacted logs. Reproduce using synthetic/approved de-identified input, fix the relevant layer, add regression coverage, and update API/user/maintenance docs.

For features, update requirements and data-flow/privacy notes alongside implementation. Changes to auth, upload handling, prediction output, persistence, or migrations require backend/database review as well as UI review.

## Limits

There is no scheduled backup, backup encryption, automatic retention/pruning, external alert delivery, shared rate limiter, or rollback automation. PostgreSQL does not itself make research data safe. Hosted operation requires an approved operator, access model, storage and retention policy, and deployment review.
