# API Integration

## Purpose and scope

The browser interface and the local Flask service communicate through a same-origin JSON and multipart API. Flask serves the UI and API from `127.0.0.1:5000`; the browser does not call a third-party inference service. Session cookies are sent with same-origin requests. There is no CORS setup because the current interface and API share one origin.

## Browser-to-API flow

```mermaid
sequenceDiagram
    actor Researcher
    participant UI as Browser UI
    participant API as Flask API
    participant DB as Local SQLite
    participant Model as Local inference model

    UI->>API: GET /auth/status
    API-->>UI: configured, authenticated, role
    Researcher->>UI: Sign in
    UI->>API: POST /login (JSON credentials)
    API-->>UI: signed HttpOnly session cookie + role
    UI->>API: GET /status and GET /history
    API-->>UI: model readiness and saved summaries
    Researcher->>UI: Select up to 10 images and analyze
    UI->>API: POST /analysis-batches (JSON count)
    loop One image at a time
        UI->>API: POST /predict (multipart image and batch fields)
        API->>Model: Validate, preprocess, classify, create Grad-CAM
        Model-->>API: probabilities and encoded image views
        API->>DB: Save summary only
        API-->>UI: prediction JSON
    end
    UI->>API: POST /analysis-batches/{id}/complete
    UI->>API: GET /history and GET /history/summary
    API-->>UI: updated private local records
```

The UI also supports `DELETE /history/{id}`. It asks for confirmation before removing a batch and its prediction summaries. Refresh, successful analysis, and deletion all reload the history and aggregate summary.

## Endpoint contracts

| Method and path | Access | Request | Successful response |
| --- | --- | --- | --- |
| `GET /auth/status` | Public | None | `{ "configured": true, "authenticated": false, "role": null }` (values reflect local setup/session). |
| `POST /login` | Public | JSON `{ "username": "…", "password": "…" }` | `{ "authenticated": true, "role": "researcher" }`; sets a signed session cookie. |
| `POST /logout` | Public | None | `{ "authenticated": false }`; clears the session. |
| `GET /status` | `analyze` | None | `{ "ready": true, "history_enabled": true }`. `ready` checks checkpoint file availability only. |
| `POST /analysis-batches` | `analyze` | JSON `{ "expected_count": 1..10 }` | `201` with `{ "batch_id": "…", "status": "running" }`. |
| `POST /predict` | `analyze` | Multipart `image`, `batch_id`, `item_index` | `probs`, `oa_probability`, `grade`, `batch_id`, `inverted`, `original`, and `heatmap`. Image data fields are base64 PNG strings. |
| `POST /analysis-batches/{id}/complete` | `analyze` | JSON `{ "failure_count": 0..10 }` | Batch ID and final status (`completed`, `partial`, or `failed`). |
| `GET /history?limit=20` | `analyze` | Optional limit, capped at 100 | Latest owned batches and prediction values; no image names or bytes. |
| `GET /history/summary` | `analyze` | None | Prediction count, mean KL2+ probability, and counts for KL0–KL4. |
| `DELETE /history/{id}` | `analyze` | Batch ID | `{ "deleted": true }`; deletes the batch and child predictions. |

## Request examples

The browser uses the session cookie automatically. These examples show the request shapes; replace placeholders locally and do not save a real password or session cookie in shared shell history or a repository.

Sign in with JSON:

```http
POST /login HTTP/1.1
Content-Type: application/json

{"username":"<configured researcher>","password":"<local password>"}
```

Create a batch for two images:

```http
POST /analysis-batches HTTP/1.1
Content-Type: application/json
Cookie: session=<signed session cookie>

{"expected_count":2}
```

Submit one image as multipart form data. The `item_index` is one-based and must be between 1 and the batch's expected image count. A direct single-image request may omit `batch_id` and `item_index`; the API then creates and completes a one-image history batch automatically.

```http
POST /predict HTTP/1.1
Content-Type: multipart/form-data; boundary=<generated boundary>
Cookie: session=<signed session cookie>

image=<JPG or PNG file>
batch_id=<batch UUID>
item_index=1
```

Typical successful prediction response (image strings shortened):

```json
{
  "probs": [0.05, 0.12, 0.55, 0.20, 0.08],
  "oa_probability": 0.83,
  "grade": 2,
  "batch_id": "<batch UUID>",
  "inverted": false,
  "original": "<base64 PNG>",
  "heatmap": "<base64 PNG>"
}
```

`grade` is the index of the highest-probability class (0–4). `oa_probability` is the sum of KL2, KL3, and KL4 probabilities. These are model outputs, not clinical findings.

## Error responses

Errors use JSON `{ "error": "Human-readable message", "code": "STABLE_CODE" }`.

| HTTP status | Common code | Meaning |
| ---: | --- | --- |
| 400 | `CREDENTIALS_REQUIRED`, `IMAGE_REQUIRED`, `INVALID_BATCH` | Required JSON, upload, count, or item index is missing/invalid. |
| 401 | `AUTH_REQUIRED`, `INVALID_CREDENTIALS` | Sign in or check the local credentials. |
| 403 | `FORBIDDEN` | Signed-in session lacks the required role permission. |
| 404 | `BATCH_NOT_FOUND` | Batch does not exist, belongs to another owner, or is already complete. |
| 413 | `UPLOAD_TOO_LARGE` | Request is over the 20 MiB server limit. |
| 415 | `UNSUPPORTED_MEDIA_TYPE` | Extension and declared JPG/PNG MIME type do not match an accepted upload type. |
| 422 | `INVALID_IMAGE` | Inference could not decode or accept the image format/dimensions. |
| 429 | `LOGIN_RATE_LIMITED` | At least five failed login attempts occurred from this address in the current 15-minute window. `Retry-After` is included. |
| 500 | `INFERENCE_FAILED`, `INVALID_PREDICTION_RECORD` | Local model execution or result persistence failed. Internal details are logged server-side. |
| 503 | `AUTH_NOT_CONFIGURED`, `AUTH_MISCONFIGURED`, `DATABASE_UNAVAILABLE` | Local auth or history storage is not configured/available. |

The UI handles `401` by clearing in-memory results and returning to sign-in; other errors are shown beside the relevant action. The login throttle is in-process and resets at restart.

## Data handling

Uploads are sent only to the local Flask service. The service validates the extension, MIME type, and decoded image, writes a temporary file for inference, and removes it when processing finishes. The database stores the batch and prediction summary, but not image bytes or original filenames. The browser temporarily retains filenames and rendered images in memory so it can display results during the current page session; signing out clears that state.

## Implementation files

- Browser requests and result/history rendering: `app/static/index.html`
- Flask endpoint definitions and access checks: `backend/server.py`
- Model request handling: `backend/inference.py`
- SQLite query functions and migrations: `database/database.py` and SQL files in `database/`
- Full architecture and endpoint tables: [system architecture](system-architecture.md)

## Current boundaries

This contract is for one loopback-only researcher account. It has no public deployment, CORS, external API key, multi-user account system, streaming, or API version prefix. State-changing requests do not yet use CSRF tokens or explicit Origin validation. `GET /status` confirms that a checkpoint file exists; it does not load and validate checkpoint compatibility. Any hosted deployment, multi-user history, or external client needs separate authentication, transport, retention, and deployment decisions.
