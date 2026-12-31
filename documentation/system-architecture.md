# System Architecture Design

## 1. Purpose and architecture status

This document describes how the current Knee OA research project is organized and how its parts communicate. It covers the research pipeline and the local inference application with private SQLite prediction history.

The architecture below is based on the current repository implementation. The local app uses SQLite for batch and prediction summaries. Its populated database remains private and is ignored by Git, while migration SQL and query code are public source.

## 2. System overview

The project has two largely separate execution paths:

1. **Offline research workflow** — Python command-line modules read an authorized dataset, preprocess images, train and evaluate models, and write metrics and figures to a local results directory.
2. **Local inference application** — a browser opens the static interface served by Flask. The browser sends one image at a time to the Flask API. The inference adapter loads a configured checkpoint, preprocesses the image, runs the model and Grad-CAM, then returns the result to the browser.

GitHub stores the source code and public documentation. In the current `main` tree, dataset files, model checkpoints, and generated research outputs are excluded according to the ignore rules. Earlier public commits in this repository do contain tracked versions of the checkpoint and research results, so those artifacts remain available through Git history even though they are absent from the current tree.

```mermaid
flowchart LR
    Researcher[Researcher]
    Browser[Browser<br/>static HTML, CSS, JavaScript]
    Flask[Flask app<br/>127.0.0.1:5000]
    API[Routes<br/>/, /auth/status, /login, /logout,<br/>/status, /predict]
    Adapter[Inference adapter<br/>backend/inference.py]
    Prep[Image read and preprocessing<br/>grayscale, inversion, resize, normalize]
    Model[ConvNeXt-Tiny<br/>soft-label 5-class checkpoint]
    Explain[Grad-CAM heatmap]
    Temp[Temporary upload file<br/>removed after request]

    Dataset[Authorized dataset<br/>local or hosted research environment]
    Research[Research CLI pipeline<br/>data, train, metrics, XAI]
    Results[Local results directory<br/>runs, tables, figures]
    GitHub[Public GitHub repository<br/>code and documentation]

    Researcher --> Browser
    Browser -->|GET page and status| Flask
    Browser -->|POST one image| Flask
    Flask --> API
    API --> Adapter
    Adapter --> Temp
    Temp --> Prep
    Prep --> Model
    Model -->|probabilities and predicted grade| API
    Model --> Explain
    Explain -->|heatmap| API
    API -->|JSON response| Browser
    Dataset --> Research
    Research --> Results
    Results -->|selected checkpoint via KOA_WEIGHTS| Model
    Researcher --> GitHub
```

The diagram shows the current local app and research workflow. It does not represent a cloud-hosted service or a clinical integration.

## 3. Frontend architecture

### 3.1 Components

The frontend is a single static page in `app/static/index.html`. It uses browser-native HTML, CSS, and JavaScript. There is no frontend build system or client-side framework.

| Frontend area | Responsibility |
| --- | --- |
| Header and navigation | Move between analysis, results, methodology, project information, and the research-use disclaimer. |
| Upload area | Accept JPG and PNG files, support browse and drag/drop, show image previews, remove individual images, and clear the selection. The browser limits the selected queue to 10 images. |
| Status and progress | Show model readiness, unsupported-file notices, per-image progress, server errors, and completion messages. Status text uses a live region for assistive technology. |
| Results table | Show each completed image, predicted KL grade, confidence, and a details action. |
| Detail panel | Show the processed X-ray, Grad-CAM overlay, heatmap opacity control, KL0–KL4 probabilities, and the KL2-or-higher probability. |
| Print view | Build a printable report for completed predictions when the user chooses Save report as PDF in the browser print dialog. |
| Methodology and disclaimer | Explain the research workflow and communicate that output is not a medical diagnosis. |

### 3.2 Frontend state and request flow

The page keeps selected files, completed predictions, and the busy flag in browser memory. It does not persist this state after the page is closed or refreshed. The browser checks `/auth/status`, then shows a local sign-in gate or opens the workspace. After authentication it requests `/status`. On analysis, it sends each selected file as a separate request to `/predict` in sequence. A failed image does not prevent later selected images from being attempted.

```mermaid
flowchart TD
    Start[Page loads] --> Auth[GET /auth/status]
    Auth -->|Not signed in| Login[POST /login]
    Login --> Status[GET /status]
    Auth -->|Signed in| Status
    Status --> Ready{Checkpoint file present?}
    Ready -->|No| Notice[Show model unavailable notice]
    Notice --> Idle[Allow image selection]
    Ready -->|Yes| Idle
    Idle --> Select[Browse or drop JPG/PNG]
    Select --> Preview[Preview selected files<br/>up to 10]
    Preview --> Analyze[Analyze selected images]
    Analyze --> Next{More files?}
    Next -->|Yes| Post[POST current file to /predict]
    Post --> Outcome{Request succeeded?}
    Outcome -->|Yes| Save[Keep response in browser memory]
    Outcome -->|No| Error[Show error for this file]
    Save --> Next
    Error --> Next
    Next -->|No| Table[Render completed results]
    Table --> Detail[Open image details and heatmap]
    Detail --> Print[Print report if requested]
```

### 3.3 Frontend constraints

- File type and count checks in the browser improve the normal user flow. The server still needs its own file type, size, and image-dimension validation before any broader deployment.
- The browser does not connect directly to SQLite or upload to a third-party inference API. It calls the same-origin local Flask server, which stores permitted prediction summaries.
- Individual predictions live in memory until the page is cleared or closed. Printing produces a report from those completed in-memory responses.
- The browser does not include model identity/version in each result because the current inference response does not provide it.

## 4. Backend architecture

### 4.1 Flask service and inference layers

`backend/server.py` starts a Flask development server bound to `127.0.0.1:5000`. It serves the static page, checks a locally configured researcher login, and exposes authenticated readiness and prediction routes. `backend/inference.py` is the model adapter. It resolves the checkpoint path from `KOA_WEIGHTS` or the default `app/weights/best.pt` path. See the [backend development guide](backend-development.md) for route contracts and request validation.

The adapter loads the model lazily onto CPU and caches it in process memory after the first inference. The current application model is ConvNeXt-Tiny with a five-class soft-label head. It reads an image in grayscale, checks for a likely inversion, applies the research preprocessing pipeline, calculates class probabilities, selects the highest-probability grade, and creates a Grad-CAM heatmap.

```mermaid
flowchart TD
    HTTP[HTTP request] --> Route[Flask route in backend/server.py]
    Route --> Check[Check image field and checkpoint path]
    Check -->|Missing image| E400[400 JSON error]
    Check -->|Checkpoint path missing| E503[503 JSON error]
    Check -->|Inputs present| Save[Save upload to OS temporary path]
    Save --> Adapter[backend/inference.py]
    Adapter --> Load[Lazy-load and cache model]
    Load --> Read[OpenCV grayscale read]
    Read --> Invert[Detect and correct inversion]
    Invert --> Prep[Research preprocessing and normalization]
    Prep --> Infer[PyTorch forward pass]
    Infer --> Probs[Five class probabilities]
    Infer --> CAM[Grad-CAM for predicted class]
    Probs --> Encode[Encode processed image and heatmap as PNG base64]
    CAM --> Encode
    Encode --> Json[Return JSON]
    Save --> Cleanup[Delete temporary file in finally block]
```

### 4.2 Backend responsibilities

- Serve the interface from the same origin as the API.
- Verify the configured researcher account and issue/clear the signed local session cookie.
- Enforce the role's `analyze` permission on readiness and prediction routes.
- Report whether a checkpoint path exists.
- Accept a multipart image field for prediction with request-size, MIME, decoded-format, and dimension checks.
- Create a temporary file using the uploaded filename extension, call inference, and remove the temporary file after request processing.
- Return the grade, five probabilities, KL2-or-higher probability, inversion flag, processed image, and heatmap.
- Keep model objects in the Flask worker process memory after lazy initialization.

### 4.3 Backend boundaries and deployment notes

The current app is a local research demo with one `.env`-configured researcher account. It has no user database, account management, queue, background worker, or multi-process model service. Local startup uses Flask's development server and binds to loopback. A separate Waitress/Caddy deployment path is prepared in the [deployment and hosting plan](deployment-hosting.md), but it is not configured on a host and does not remove the runtime, CSRF, privacy, and operations gates listed there.

Before exposing the service on a network, the prepared production serving and HTTPS settings need to be configured, alongside a deployment-grade rate limiter, CSRF/Origin protection, structured logging that avoids image content, and an explicit retention policy. The current app already has local session authentication, route permission checks, a request size cap, image validation, and a process-local login throttle. Those local controls do not make it a hosted service.

## 5. Database and storage architecture

### 5.1 Current database and storage architecture

The local application stores completed analysis-batch metadata and prediction summaries in SQLite at `instance/koa_history.sqlite3` by default. The file is private and ignored by Git. The browser keeps current results in memory. Each image is temporarily written by Flask, used for inference, and removed. The database does not contain image bytes, source filenames, or passwords.

The offline research workflow is separate. It reads an authorized dataset from a local or hosted research environment and writes checkpoints, metrics, predictions, tables, and figures to a filesystem results directory. These outputs are excluded from ordinary public Git tracking in the current tree. The public repository contains a placeholder directory and documentation, not the current generated experiment artifacts. Earlier tracked versions, if any, remain in commit history unless that history is separately rewritten.

```mermaid
flowchart LR
    BrowserState[Browser memory<br/>selected files and current results]
    TempFile[OS temp folder<br/>one request image]
    HistoryDB[Private SQLite file<br/>batches and prediction summaries]
    CheckpointDisk[Local model checkpoint<br/>configured path, excluded from current tree]
    ModelRAM[Flask process memory<br/>loaded checkpoint]
    Data[Research dataset<br/>local or authorized hosted storage]
    Out[Research outputs<br/>local results directory]
    Git[GitHub<br/>source and public documentation]

    API[Flask service] -->|temporary validated upload| TempFile
    BrowserState -->|authenticated same-origin request| API
    API -->|batch and prediction summaries| HistoryDB
    API -->|history query/delete| HistoryDB
    TempFile -->|deleted after inference| ModelRAM
    CheckpointDisk -->|lazy load on first inference| ModelRAM
    ModelRAM -->|response only| BrowserState
    Data -->|training/evaluation| Out
    Git -. no raw data, checkpoint, or generated results .-> Data
    Git -.-> Out
```

### 5.2 Current schema and relationships

`database/001_initial_schema.sql` creates the tables below. `database/002_history_indexes.sql` adds indexes for owner history and grade aggregation. `database/database.py` records applied versions in `schema_migrations` and runs parameterized reads, inserts, completion updates, aggregation, and owner-scoped deletes.

| Table | Key fields | Relationship and purpose |
| --- | --- | --- |
| `schema_migrations` | `version`, `migration_name`, `applied_at` | Migration ledger; one row per applied SQL migration. |
| `model_versions` | `id`, `model_name`, `version_label`, `created_at` | One logical model label may be referenced by many batches. It stores a label, not a checkpoint path or weight bytes. |
| `analysis_batches` | `id` (UUID), `owner_username`, `model_version_id`, `status`, `expected_count`, `failure_count`, `started_at`, `finished_at` | A selected queue and its overall completion state; foreign key to `model_versions`. |
| `predictions` | `id`, `batch_id`, `item_index`, `predicted_grade`, `probabilities_json`, `oa_probability`, `inverted`, `created_at` | One summary per successful queue item; foreign key to `analysis_batches`, unique item index per batch. |

One batch references one model version; one batch can contain up to 10 successful prediction rows. Failed items contribute to the batch's `failure_count` but do not create a prediction row. Deleting a batch cascades to its predictions. The local image remains temporary, and each user can delete their own stored batch through the API.

```mermaid
erDiagram
    MODEL_VERSIONS ||--o{ ANALYSIS_BATCHES : identifies
    ANALYSIS_BATCHES ||--o{ PREDICTIONS : contains

    MODEL_VERSIONS {
        string id PK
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
        string id PK
        string batch_id FK
        int item_index
        int predicted_grade
        json probabilities
        float oa_probability
        boolean inverted
        datetime created_at
    }
```

### 5.3 Optional hosted-service design

If a future approved scope requires multiple users or shared history, use PostgreSQL for identities, model versions, batches, and prediction metadata, plus private object storage for any retained images. Enforce user-level authorization, encryption in transit and at rest, least-privilege service credentials, audit events, retention limits, backups, and deletion handling. This hosted design is not implemented and must not be inferred from the current app.

## 6. API architecture

### 6.1 Current endpoints

| Method and path | Purpose | Request | Success response | Current errors |
| --- | --- | --- | --- | --- |
| `GET /` | Serve the static application page. | No body. | `index.html`. | Flask static-file error if the file is unavailable. |
| `GET /auth/status` | Report local sign-in configuration and session state. | No body. | JSON with `configured`, `authenticated`, and `role`. | `200`; the UI displays setup guidance if auth is not configured. |
| `POST /login` | Create a researcher session. | JSON with `username` and `password`. | JSON with `authenticated` and `role`. | `400` missing fields, `401` invalid credentials, `429` rate-limited, `503` missing or invalid auth config. |
| `POST /logout` | Clear the local session. | No body. | `{"authenticated": false}`. | `200`. |
| `GET /status` | Report checkpoint file availability and history support. | No body; requires `analyze`. | JSON such as `{"ready": true, "history_enabled": true}`. | `401` unauthenticated, `403` missing permission. `ready` checks file existence only and does not prove that the checkpoint can be loaded. |
| `POST /analysis-batches` | Begin a history batch. | JSON `{ "expected_count": 1..10 }`; requires `analyze`. | JSON containing `batch_id` and `running` status. | `400` invalid count or body; `503` local database unavailable. |
| `POST /predict` | Analyze one image and store a summary. | Multipart field `image`, optional `batch_id` and `item_index`; requires `analyze`. | JSON shown below plus `batch_id`. | `400` missing/invalid fields, `413` too large, `415` unsupported type, `422` invalid decoded image, `500` inference failure, or `503` database unavailable. |
| `POST /analysis-batches/{id}/complete` | Finalize a batch. | JSON `{ "failure_count": 0..10 }`; requires `analyze`. | Final batch status. | `400` count mismatch, `404` missing/finished batch, or `503` database unavailable. |
| `GET /history` | List private prediction summaries. | Optional `limit` query parameter; requires `analyze`. | JSON batches with model label, status, and probability summaries. | `503` database unavailable. |
| `GET /history/summary` | Aggregate prediction history. | No body; requires `analyze`. | Count, mean OA probability, and KL-grade counts. | `503` database unavailable. |
| `DELETE /history/{id}` | Delete one batch and its prediction rows. | Batch UUID; requires `analyze`. | `{ "deleted": true }`. | `404` missing batch or `503` database unavailable. |

Example successful response structure. Values are illustrative and not a prediction result.

```json
{
  "probs": [0.05, 0.12, 0.51, 0.24, 0.08],
  "oa_probability": 0.83,
  "grade": 2,
  "inverted": false,
  "original": "<base64-encoded PNG>",
  "heatmap": "<base64-encoded PNG>"
}
```

The browser associates the returned result with the selected filename. The API response itself does not return the filename. The `grade` value is the zero-based index of the largest probability, corresponding to KL0 through KL4.

### 6.2 Current request sequence

```mermaid
sequenceDiagram
    actor User
    participant UI as Browser interface
    participant Flask as Flask API
    participant Adapter as Inference adapter
    participant Disk as OS temp file
    participant Model as PyTorch model and Grad-CAM

    User->>UI: Select one or more JPG/PNG files
    UI->>Flask: GET /auth/status
    Flask-->>UI: configured and authenticated state
    UI->>Flask: POST /login when needed
    UI->>Flask: GET /status with signed session
    Flask->>Adapter: available()
    Adapter-->>Flask: checkpoint path exists or not
    Flask-->>UI: {ready, history_enabled}
    UI->>Flask: POST /analysis-batches
    Flask-->>UI: batch UUID
    loop Each selected image, sequentially
        UI->>Flask: POST /predict multipart image, batch UUID, item index
        Flask->>Disk: Save temporary upload
        Flask->>Adapter: predict(temp path)
        Adapter->>Model: preprocess and infer
        Model-->>Adapter: probabilities and heatmap
        Adapter-->>Flask: encoded images and inference values
        Flask->>Disk: Delete temporary upload
        Flask-->>UI: JSON result or error
    end
    UI->>Flask: POST /analysis-batches/{id}/complete
    UI->>Flask: GET /history or DELETE /history/{id}
    UI-->>User: Results, probabilities, explanation, print view
```

### 6.3 API behavior and current gaps

- The browser sends separate requests rather than one multi-image API request. It processes its queue sequentially and can show partial completion if some requests fail.
- The current API contract has stable error codes, but no schema version, model version, or request identifier.
- The server caps requests at 20 MiB and the inference adapter validates decoded image format and dimensions. The browser's 10-image selection count is enforced client-side; each image is a separate request.
- The server checks whether the checkpoint file exists, while model load compatibility is discovered only during inference.
- The image and heatmap are embedded as base64 in JSON. This keeps the current same-origin flow simple but increases response size. A future API could return image URLs or binary content if larger batches or hosted traffic require it.
- CORS configuration is not needed for the current same-origin local page. Cross-origin access should not be enabled without a clear deployment need and security review.

### 6.4 Future API improvements, if selected

1. Enforce the browser's batch count on a server-side batch endpoint if a batch API is introduced; current separate requests already validate each image.
2. Add a stable response schema version, model/checkpoint identifier, and error code.
3. Add request IDs and structured logs that record timing and status but do not log image content or sensitive filenames.
4. Use a batch endpoint only if measured request overhead or user requirements justify it. Preserve a per-image status in any batch response.
5. Add production WSGI serving, HTTPS with secure cookies, and deployment-grade throttling only for an approved network deployment.

## 7. Research pipeline architecture

The command-line research modules form an offline path that does not depend on the Flask server.

```mermaid
flowchart LR
    Dataset[Authorized image folders<br/>train / val / test, KL0-KL4]
    Audit[integrity.py<br/>counts, near-duplicates, inversion suspects]
    Data[data.py<br/>scan, preprocess, cache, task mapping]
    Grid[run_all.py<br/>staged experiment grid]
    Train[train.py<br/>optimization and checkpoint selection]
    Models[models.py and losses.py<br/>backbones and ordinal objectives]
    Metrics[metrics.py<br/>aggregate.py]
    External[external.py<br/>separate labeled dataset evaluation]
    XAI[xai.py and roi_tools.py<br/>saliency, faithfulness, optional ROI]
    Results[Local results/<br/>runs, tables, figures, XAI outputs]

    Dataset --> Audit
    Dataset --> Data
    Audit --> Data
    Data --> Grid
    Grid --> Train
    Train --> Models
    Models --> Metrics
    Metrics --> Results
    Results --> External
    Results --> XAI
    External --> Results
    XAI --> Results
```

The trained checkpoint can be supplied to the local app through `KOA_WEIGHTS`. This handoff is a file path configuration, not a connection from the app to the training pipeline or a database.

## 8. Third-party and privacy boundaries

- The demo binds to `127.0.0.1`. Browser image requests go to the same-origin Flask service; inference runs locally with PyTorch.
- Uploaded image files are held temporarily for inference and removed after processing. Local SQLite stores batch and prediction summaries, not image bytes or original filenames.
- Kaggle Notebooks are used for the documented research workflow. Dataset access must be authorized; credentials and notebook secrets must not be committed to Git. Review output and sharing settings before exporting artifacts.
- GitHub hosts the public project and separate private backend/database repositories. The current public tree excludes private source, but earlier public commits may still expose previously tracked files and artifacts.
- No email, payment, maps, analytics, or hosted AI API is connected. The decision and adoption gates are documented in [Third-Party Integrations](third-party-integrations.md).
- The interface disclaimer communicates that output is not a diagnosis. Model explanation maps are not validated clinical findings.
- A hosted service would need a new deployment threat model, access controls, image handling policy, logging/retention rules, and production operations plan before implementation.

## 9. Architecture decisions and open questions

| Decision | Current answer | Revisit when |
| --- | --- | --- |
| Frontend framework | Static HTML/CSS/JavaScript, no build step. | A confirmed need for complex multi-page state or a maintained component system appears. |
| Backend | Flask local service and in-process PyTorch inference. | Hosting, concurrent users, or production operations are approved. |
| Database | Private local SQLite stores batch and prediction summaries. | Shared users, governed central storage, or durable multi-device history is approved. |
| Model serving | One lazy-loaded process-local model from a configured checkpoint. | Measured throughput or hardware requirements need a separate inference service. |
| External platforms | GitHub for source; Kaggle Notebooks for research compute. No external app API calls. | An approved user workflow requires a named provider and reviewed data flow. |
| API transport | Same-origin JSON and multipart API with base64 PNG outputs. | Larger payloads, batch throughput, or external clients justify a versioned binary/URL response contract. |
| Deployment boundary | Localhost only. | A network-accessible deployment is explicitly approved and security controls are designed. |

## 10. Source files

- Frontend: `app/static/index.html`
- API and local server: `backend/server.py`
- Model loading and inference: `backend/inference.py`
- Training configuration and mappings: `src/knee_oa_xai/config.py`
- Data preparation: `src/knee_oa_xai/data.py` and `integrity.py`
- Models and objectives: `src/knee_oa_xai/models.py` and `losses.py`
- Training and experiment orchestration: `src/knee_oa_xai/train.py` and `run_all.py`
- Metrics and summary generation: `src/knee_oa_xai/metrics.py` and `aggregate.py`
- External evaluation and explainability: `src/knee_oa_xai/external.py`, `xai.py`, and `roi_tools.py`
