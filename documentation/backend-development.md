# Backend Development

## Stack and layout

The local API uses Python, FastAPI, and Pydantic. The inference adapter remains in Python and calls the existing PyTorch/OpenCV pipeline. Database access is through SQLAlchemy with schema changes tracked by Alembic in the private `database/` repository.

## Local API startup

1. Clone the private `backend/` and `database/` repositories into the project root.
2. Copy `.env.example` to `.env`, configure a bootstrap administrator password hash and a private `KOA_SESSION_SECRET`, and set the authorized checkpoint path.
3. Start PostgreSQL with `docker compose up -d postgres`.
4. Install `requirements-app.txt` in the project virtual environment.
5. Start the API with `python -m uvicorn backend.server:app --reload --host 127.0.0.1 --port 8000`.
6. Start the frontend with `npm --prefix frontend install` and `npm --prefix frontend run dev`.

`START_APP.bat` automates the local sequence on Windows. Open `http://127.0.0.1:5173`. FastAPI's interactive OpenAPI page is at `http://127.0.0.1:8000/docs`.

## API behavior

All browser routes are under `/api`. They cover liveness/readiness, account registration, sign-in/out, password changes, administrator user management, checkpoint status, analysis batches, prediction upload, history, summary, and deletion. Each account has its own saved history. New registration is controlled by `KOA_ALLOW_REGISTRATION`; hosted deployments must decide whether it is open, invite-only, or disabled. The frontend uses a same-origin Vite proxy in development. Keep errors generic in browser responses and avoid logging image contents, upload filenames, passwords, session cookies, or prediction payloads.

Usernames are normalized to lowercase and must be 3–32 characters. Passwords need at least 8 characters and are stored as Werkzeug password hashes. Password changes increment a session version so other signed-in sessions become invalid. Forgotten-password email recovery is not implemented; it requires a configured, verified mail provider and a reviewed token-delivery policy before public hosting.

`POST /api/predict` accepts JPG/PNG uploads up to 20 MiB. The route validates MIME and extension, then the adapter validates decoded image content and dimensions. Temporary files are removed in a `finally` block. The image itself and its original filename are not persisted.

## Database changes

Add schema changes as a new Alembic revision under `database/migrations/versions/`. Review both upgrade and downgrade behavior and create a protected PostgreSQL backup before applying a production migration. Do not edit schema directly on an active deployment.

## Maintenance boundaries

The in-memory login and registration limiters are appropriate only for this local single-process app. A hosted deployment needs a shared limiter, CSRF/origin protection, managed secret storage, TLS, access policy, email recovery if required, tested backups, and application/runtime review before exposure.
