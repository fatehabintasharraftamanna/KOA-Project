# Backend Development

## Scope

The backend is a local Flask service that serves the browser application, checks a configured researcher account, validates image uploads, and calls the existing PyTorch inference adapter. It binds to `127.0.0.1:5000`; this implementation is for a local research prototype, not a public hosted service.

## Request flow

```mermaid
flowchart LR
    Browser[Browser UI] -->|GET page, auth status| Flask[Flask server<br/>loopback only]
    Browser -->|POST login/logout| Session[Signed Flask session]
    Browser -->|GET status / POST predict| Guard[analyze permission guard]
    Guard -->|temporary validated image| Inference[backend/inference.py]
    Inference --> Model[Local checkpoint and PyTorch model]
    Model -->|probabilities, images, heatmap| Browser
```

The browser keeps current analysis results in memory. The backend stores private prediction summaries in a local SQLite database, but does not store account passwords, image bytes, or uploaded filenames. Each upload is written to a temporary file for inference and removed when the request finishes.

The backend and database implementation are separated into `backend/` and `database/`; these folders are excluded from the public repository. Local database files, SQLite journals, database dumps/backups, and designated private storage directories are also ignored by Git. The database defaults to `instance/koa_history.sqlite3`; `KOA_DATABASE_PATH` can point to a different private path. Only metadata and prediction summaries are saved.

## Authentication and authorization

Set `KOA_APP_USERNAME`, `KOA_APP_PASSWORD_HASH`, and `KOA_SESSION_SECRET` in the local `.env`. Generate a password hash and session secret with the commands in the [development environment setup guide](development-environment-setup.md). `.env` is ignored by Git. The application does not include public registration or a default password.

Flask issues a signed, HTTP-only, `SameSite=Lax` cookie with an eight-hour lifetime. Session contents contain the configured username and role, not the password. `KOA_COOKIE_SECURE` is false by default for loopback HTTP development; set it to `true` behind a trusted HTTPS reverse proxy. See the [deployment and hosting plan](deployment-hosting.md).

The current role map is intentionally small: `researcher` has the `analyze` permission. `GET /status` and `POST /predict` require this permission. Missing authentication returns `401`, an authenticated role without permission returns `403`, and missing auth configuration returns `503`. There is no separate administrator role.

Login attempts are limited in process to five failures per client address within a 15-minute window. The counter resets when the process restarts. This is a local guardrail, not a distributed rate limiter.

## API contract

All errors use JSON shaped as `{"error":"Human-readable message","code":"STABLE_CODE"}`.

| Method and route | Access | Request | Response |
| --- | --- | --- | --- |
| `GET /` | Public | None | Static single-page application with sign-in gate. |
| `GET /auth/status` | Public | None | `configured`, `authenticated`, and current `role` (or `null`). |
| `POST /login` | Public | JSON `{ "username": "…", "password": "…" }` | `200` with authenticated role; `400` for missing fields; `401` for invalid credentials; `429` while rate-limited; `503` if auth setup is missing or invalid. |
| `POST /logout` | Public | None | Clears the signed session and returns `{ "authenticated": false }`. |
| `GET /status` | `analyze` | None | `{ "ready": boolean }` indicating whether the configured checkpoint file exists. |
| `POST /analysis-batches` | `analyze` | JSON `{ "expected_count": 1..10 }` | Creates a private history batch and returns its UUID. |
| `POST /predict` | `analyze` | Multipart `image`, `batch_id`, and one-based `item_index` (batch fields optional for a one-image direct request) | Five KL probabilities, OA probability, predicted grade, inversion flag, processed image and Grad-CAM image as base64 PNGs. A private summary row is saved. |
| `POST /analysis-batches/{id}/complete` | `analyze` | JSON `{ "failure_count": 0..10 }` | Finalizes the batch as completed, partial, or failed after checking the stored success count. |
| `GET /history?limit=20` | `analyze` | Optional limit, capped at 100 | Returns the signed-in researcher's batch summaries and prediction values; contains no image names or image bytes. |
| `GET /history/summary` | `analyze` | None | Returns total prediction count, mean OA probability, and counts grouped by predicted KL grade. |
| `DELETE /history/{id}` | `analyze` | Batch UUID | Deletes the batch and cascades deletion to its prediction rows. |

`POST /predict` accepts at most 20 MiB of request content. It requires a `.jpg`, `.jpeg`, or `.png` extension paired with the expected MIME type. Decoded images must be JPEG or PNG, at least 32×32 pixels, no dimension above 12,000 pixels, and no more than 40 megapixels. Invalid image content returns `422`; unsupported extension/MIME returns `415`; oversized requests return `413`. The model adapter checks the decoded image before loading the model.

The readiness endpoint checks that a checkpoint path exists; it does not prove that the checkpoint is readable or compatible. Inference failures return a generic message to the browser and write diagnostic details to the local server log.

## Database schema and migrations

`database/database.py` uses Python's built-in `sqlite3`; no ORM or extra database package is required. Migration `001_initial_schema.sql` creates the tables and constraints. Migration `002_history_indexes.sql` adds indexes for recent owner history and grade aggregation. `schema_migrations` records each applied file so rerunning the migration command only applies pending versions.

```mermaid
erDiagram
    MODEL_VERSIONS ||--o{ ANALYSIS_BATCHES : identifies
    ANALYSIS_BATCHES ||--o{ PREDICTIONS : contains
    MODEL_VERSIONS {
        int id PK
        string model_name
        string version_label
        datetime created_at
    }
    ANALYSIS_BATCHES {
        string id PK
        string owner_username
        int model_version_id FK
        string status
        int expected_count
        int failure_count
        datetime started_at
        datetime finished_at
    }
    PREDICTIONS {
        int id PK
        string batch_id FK
        int item_index
        int predicted_grade
        json probabilities_json
        float oa_probability
        boolean inverted
        datetime created_at
    }
```

`schema_migrations` stores migration version, filename, and applied time. Python query functions use parameterized SQL. Owner-scoped history reads and deletes prevent one session from requesting another username's rows. Prediction image and filename fields are intentionally absent from the schema. SQLite foreign keys cascade a batch deletion to its prediction rows.

The app applies pending SQL migrations at startup. To apply and list them manually:

```powershell
.\.venv\Scripts\python.exe scripts\migrate_local_db.py
```

The database defaults to ignored `instance/koa_history.sqlite3`. `KOA_DATABASE_PATH`, `KOA_MODEL_NAME`, and `KOA_MODEL_VERSION` can be set in `.env`. The default model version is `unversioned`; assign a reviewed label when the checkpoint changes.

## Dependencies and running

The service uses Flask, `python-dotenv`, Pillow, and the existing PyTorch, torchvision, timm, OpenCV, NumPy, and Grad-CAM stack in `requirements-app.txt`. Configure `.env`, install the app requirements, then run:

```powershell
.\.venv\Scripts\python.exe backend\server.py
```

Open `http://127.0.0.1:5000`, sign in with the local account, and check the model readiness message. The model checkpoint is not distributed in the public repository.

## Current limitations

- One configured local account; no account management, password reset, or multi-user database.
- In-memory login throttling resets on process restart.
- Session cookies use local HTTP settings and the service only binds to loopback.
- Prediction summaries persist in local SQLite; uploaded images and filenames are not stored.
- `GET /status` checks file presence, not checkpoint compatibility.
- The service and model must be running on the same computer; there is no remote API deployment or cloud storage.

These are explicit current-scope boundaries. Adding remote access, multiple users, persistent records, or clinical workflow integration requires a separate security and privacy design.
