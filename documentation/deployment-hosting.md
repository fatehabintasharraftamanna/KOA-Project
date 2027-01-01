# Deployment and Hosting Plan

**Status:** The GitHub Pages showcase is static. A hosted full-stack workspace is not yet deployed.
**Target:** Keep the GitHub Pages project showcase and link its sign-in entry to a separately hosted full-stack workspace after that service is provisioned.
**Boundary:** Academic prototype only; not a medical device or clinical service.

## Local deployment

The root `docker-compose.yml` starts PostgreSQL and the FastAPI/React application. The app image builds the Vite frontend and runs Uvicorn. Services bind to loopback for local use. The Compose PostgreSQL username/password are development-only values; do not reuse them in a hosted environment. The selected checkpoint is stored at `app/weights/best.pt` with Git LFS, included in the Docker build context, and mounted read-only by Compose.

Before starting, install Git LFS and run `git lfs pull`, clone the private `backend/` and `database/` repositories, copy `.env.example` to `.env`, and set a bootstrap administrator password hash and a random session secret. The selected checkpoint is already at the configured default path. Local registration can be enabled with `KOA_ALLOW_REGISTRATION=true`; registered users receive separate histories. Start with `docker compose up --build` or use `START_APP.bat` for the local development workflow.

## Hosted deployment gate

The GitHub Pages workflow builds with `VITE_PUBLIC_SHOWCASE=true`; Pages serves the informational frontend and cannot run FastAPI. The Pages sign-in entry can open the hosted workspace URL compiled from the GitHub Actions variable `KOA_WORKSPACE_URL`. Until that URL is set and the full-stack service is deployed, the showcase displays setup guidance rather than pretending to authenticate.

The full-stack Docker image requires the `backend/` and `database/` source directories, which are separate private repositories and are not present in the public root repository tree. The deployment build must use an authorized private build context containing both components; do not copy them into the public repository. A production service also needs PostgreSQL, the selected checkpoint, deployment secrets, TLS, and reviewed access/data policy. Verify the exact Python/PyTorch platform and checkpoint compatibility on the target host before opening it to users.

The current session middleware uses signed cookies. Keep the React app and FastAPI API on the same origin in the hosted workspace so the existing same-origin requests and session behavior remain intact. If a separate frontend/API origin is chosen, configure explicit credentialed CORS, update the API client credentials mode, and validate cookie behavior in supported browsers before release.

Required work before hosting includes:

- HTTPS termination, secure cookies, trusted proxy configuration, CSRF/Origin protections, and tested authorization boundaries.
- Replacing the in-memory login rate limiter with a shared limiter if multiple workers are used.
- Production-grade secret provisioning and rotation; no sample credentials.
- Choose open, invite-only, or administrator-created registration; configure email verification and password recovery before public account creation if the hosting policy requires them.
- Protected PostgreSQL network access, encrypted storage and backups, retention/deletion policy, and tested recovery.
- Health/readiness probes, disk and resource monitoring, redacted logs, dependency update process, and rollback plan.
- Load, concurrency, browser, accessibility, upload-limit, and real-model inference validation on the deployment platform.

## Data and model handling

PostgreSQL stores private prediction summaries but not uploaded image bytes or original filenames. Treat grades and probabilities as sensitive research data. Keep database backups, source datasets, unreviewed checkpoints, and generated results outside Git and public artifacts. The selected inference checkpoint is distributed through Git LFS. The application temporarily holds each upload for local inference and removes its temporary file after processing.

## Release checks

1. Review the source revision and dependency changes.
2. Back up PostgreSQL and verify the archive with `pg_restore --list`.
3. Apply Alembic migrations in a staging database first.
4. Verify `/api/healthz`, `/api/readyz`, login/logout, upload rejection, history access/deletion, and UI accessibility.
5. Run authorized real-model inference in a safe environment.
6. Confirm TLS, secure cookie, access restrictions, backup restore, and rollback before accepting research data.
