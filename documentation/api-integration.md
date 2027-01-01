# API Integration

The React frontend calls the FastAPI backend through same-origin `/api` routes. During development, Vite proxies those requests to `127.0.0.1:8000`; in a build, FastAPI serves `frontend/dist` and handles API calls from the same host. The browser never sends radiographs to an external inference provider.

## Endpoints

| Method and route | Access | Behavior |
| --- | --- | --- |
| `GET /api/healthz` | Public | Minimal liveness response `{ "status": "ok" }`. |
| `GET /api/readyz` | Public | Checks database access and configured checkpoint availability. Returns `503` when a component is unavailable; does not load the model. |
| `GET /api/auth/status` | Public | Returns whether local auth is configured and whether the current session is signed in. |
| `POST /api/login` | Public | JSON `{ "username": "…", "password": "…" }`; returns signed researcher session or a JSON error. |
| `POST /api/logout` | Public | Clears the session. |
| `GET /api/status` | Signed-in researcher | Reports checkpoint path availability and history support. |
| `POST /api/analysis-batches` | Signed-in researcher | JSON `{ "expected_count": 1..10 }`; creates an owner-scoped history batch. |
| `POST /api/predict` | Signed-in researcher | Multipart `image`, `batch_id`, and one-based `item_index`; returns KL probabilities, predicted grade, OA probability, processed image, and Grad-CAM output. |
| `POST /api/analysis-batches/{id}/complete` | Signed-in researcher | Finalizes a batch after success/failure counts match. |
| `GET /api/history?limit=20` | Signed-in researcher | Returns recent summary rows; limit is capped at 100. |
| `GET /api/history/summary` | Signed-in researcher | Returns count, average OA probability, and KL grade counts. |
| `DELETE /api/history/{id}` | Signed-in researcher | Removes an owned batch and cascades deletion of its predictions. |

Errors are JSON with `error` and `code` fields. FastAPI's request validation responses may also include Pydantic `detail` entries. Upload MIME and filename extension must agree with JPG/JPEG or PNG. The image decoder applies format and dimension checks before inference.

## Data flow and privacy

The browser keeps selected files and display results in memory. The backend receives one image, temporarily writes it for the existing inference adapter, returns the visual outputs, and deletes the file. PostgreSQL stores summary metadata only; it does not store raw images, original filenames, or credentials.

## Run and inspect

Start Vite and FastAPI using the [backend development guide](backend-development.md). Open FastAPI's local OpenAPI interface at `http://127.0.0.1:8000/docs`. Keep this app local until access, security, data-governance, and model-runtime reviews are complete.
