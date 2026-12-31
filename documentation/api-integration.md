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

API errors use JSON `{ "error": "…", "code": "…" }`. The UI handles `401` by clearing in-memory results and returning to sign-in. Other errors are shown next to the relevant action. Login can return `400`, `401`, `429`, or `503`; protected routes can return `401` or `403`. Upload validation can return `400`, `413`, `415`, or `422`, inference can return `500`, and local history storage can return `503`.

## Data handling

Uploads are sent only to the local Flask service. The service validates the extension, MIME type, and decoded image, writes a temporary file for inference, and removes it when processing finishes. The database stores the batch and prediction summary, but not image bytes or original filenames. The browser temporarily retains filenames and rendered images in memory so it can display results during the current page session; signing out clears that state.

## Implementation files

- Browser requests and result/history rendering: `app/static/index.html`
- Flask endpoint definitions and access checks: `backend/server.py`
- Model request handling: `backend/inference.py`
- SQLite query functions and migrations: `database/database.py` and SQL files in `database/`
- Full architecture and endpoint tables: [system architecture](system-architecture.md)

## Current boundaries

This contract is for one loopback-only researcher account. It has no public deployment, CORS, external API key, multi-user account system, streaming, or API version prefix. `GET /status` confirms that a checkpoint file exists; it does not load and validate checkpoint compatibility. Any hosted deployment, multi-user history, or external client needs separate authentication, transport, retention, and deployment decisions.
