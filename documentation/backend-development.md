# Backend Development

## Scope

The backend is a local Flask service that serves the browser application, checks a configured researcher account, validates image uploads, and calls the existing PyTorch inference adapter. It binds to `127.0.0.1:5000`; this implementation is for a local research prototype, not a public hosted service.

## Request flow

```mermaid
flowchart LR
    Browser[Browser UI] -->|GET page, auth status| Flask[Flask server<br/>loopback only]
    Browser -->|POST login/logout| Session[Signed Flask session]
    Browser -->|GET status / POST predict| Guard[analyze permission guard]
    Guard -->|temporary validated image| Inference[app/inference.py]
    Inference --> Model[Local checkpoint and PyTorch model]
    Model -->|probabilities, images, heatmap| Browser
```

The browser keeps analysis results only in memory. The backend has no database and does not save user accounts, image history, or prediction history. Each upload is written to a temporary file for inference and removed when the request finishes.

The public repository contains the app source and reviewed documentation. Local database files, SQLite journals, database dumps/backups, and designated private storage directories are ignored by Git. No database file currently exists in this project. If persistent history is added later, keep its live database and backups in private storage; publish only reviewed schema/migration source that contains no credentials or records.

## Authentication and authorization

Set `KOA_APP_USERNAME`, `KOA_APP_PASSWORD_HASH`, and `KOA_SESSION_SECRET` in the local `.env`. Generate a password hash and session secret with the commands in the [development environment setup guide](development-environment-setup.md). `.env` is ignored by Git. The application does not include public registration or a default password.

Flask issues a signed, HTTP-only, `SameSite=Lax` cookie with an eight-hour lifetime. Session contents contain the configured username and role, not the password. Because the service runs on loopback HTTP, the cookie's `Secure` flag is off; use HTTPS and secure-cookie settings before any separately reviewed hosted deployment.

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
| `POST /predict` | `analyze` | Multipart form field `image`, JPG or PNG | Five KL probabilities, OA probability, predicted grade, inversion flag, processed image and Grad-CAM image as base64 PNGs. |

`POST /predict` accepts at most 20 MiB of request content. It requires a `.jpg`, `.jpeg`, or `.png` extension paired with the expected MIME type. Decoded images must be JPEG or PNG, at least 32×32 pixels, no dimension above 12,000 pixels, and no more than 40 megapixels. Invalid image content returns `422`; unsupported extension/MIME returns `415`; oversized requests return `413`. The model adapter checks the decoded image before loading the model.

The readiness endpoint checks that a checkpoint path exists; it does not prove that the checkpoint is readable or compatible. Inference failures return a generic message to the browser and write diagnostic details to the local server log.

## Dependencies and running

The service uses Flask, `python-dotenv`, Pillow, and the existing PyTorch, torchvision, timm, OpenCV, NumPy, and Grad-CAM stack in `requirements-app.txt`. Configure `.env`, install the app requirements, then run:

```powershell
.\.venv\Scripts\python.exe app\server.py
```

Open `http://127.0.0.1:5000`, sign in with the local account, and check the model readiness message. The model checkpoint is not distributed in the public repository.

## Current limitations

- One configured local account; no account management, password reset, or multi-user database.
- In-memory login throttling resets on process restart.
- Session cookies use local HTTP settings and the service only binds to loopback.
- No persistent upload or result history.
- `GET /status` checks file presence, not checkpoint compatibility.
- The service and model must be running on the same computer; there is no remote API deployment or cloud storage.

These are explicit current-scope boundaries. Adding remote access, multiple users, persistent records, or clinical workflow integration requires a separate security and privacy design.
