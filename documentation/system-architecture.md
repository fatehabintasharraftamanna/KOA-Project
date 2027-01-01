# System Architecture

## Current application boundary

The project has two connected parts: an offline Python research pipeline and a local full-stack inference application.

```mermaid
flowchart LR
    Browser[React + TypeScript + Tailwind]
    Vite[Vite dev server / built assets]
    API[FastAPI + Pydantic]
    Model[Python inference adapter\nPyTorch + OpenCV + Grad-CAM]
    DB[(PostgreSQL)]
    Migration[SQLAlchemy + Alembic]
    Browser -->|same-origin /api JSON and multipart| API
    Vite --> Browser
    API --> Model
    API --> DB
    Migration --> DB
    Research[Python research pipeline] --> Artifacts[Private datasets, checkpoints, results]
```

## Frontend

`frontend/` contains the React application, typed API client, responsive styling, and icon components. Vite proxies `/api` to the local FastAPI process during development and builds static files for the API service to serve. The UI handles local sign-in, file selection, per-image progress, KL probabilities, Grad-CAM views, history, and deletion.

## Backend and inference

`backend/server.py` exposes the `/api` routes through FastAPI. Pydantic validates JSON inputs; the upload route checks file type and size, writes the image to a temporary file, invokes the Python inference adapter, and removes the temporary file. The adapter uses Pillow/OpenCV and the existing PyTorch checkpoint. Uploads and output image bytes are not written to the history database.

The session cookie is HTTP-only and SameSite Lax. Accounts are stored in the configured database; history is scoped by username. Login and registration throttling live in one process, so multiple hosted workers require a shared limiter. Do not expose the prototype publicly before deployment security and data-governance review.

## Database and privacy

`database/` uses SQLAlchemy and Alembic to store owner-scoped analysis batches and prediction summaries in PostgreSQL. The schema keeps timestamps, model labels, KL predictions, probabilities, OA probability, and inversion status. It does not keep uploaded radiographs, original filenames, or passwords. Batch deletion cascades to its prediction rows.

The default local database connection targets the PostgreSQL service in `docker-compose.yml`. Backups contain sensitive research summaries and must stay in protected storage. Existing SQLite history remains untouched; `scripts/migrate_sqlite_history_to_postgres.py` can explicitly copy rows into PostgreSQL and refuses duplicate batch IDs.

## Local operation

Use PostgreSQL from Docker Compose, run Vite on `127.0.0.1:5173`, and run FastAPI on `127.0.0.1:8000`. Vite proxies API traffic so browser requests and cookies remain same-origin. A production build is served by FastAPI from `frontend/dist`.

## Operational limits

`/api/healthz` checks process liveness. `/api/readyz` checks database access and loads the configured model runtime/checkpoint once; it does not validate prediction quality. The current project has no configured hosted deployment, external telemetry, managed backup schedule, shared multi-worker rate limit, or clinical validation.
