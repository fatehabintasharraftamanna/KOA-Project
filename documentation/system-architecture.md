# System Architecture Design

## 1. Purpose and architecture status

This document describes how the current Knee OA research project is organized and how its parts communicate. It covers the research pipeline and the optional local inference application.

The architecture below is based on the current repository implementation. A database is not currently used. The database section therefore documents the current file-based design and a separate optional design for a future app that needs saved analysis history.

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
    Adapter[Inference adapter<br/>app/inference.py]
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
- The current page does not call a database and does not upload to a third-party inference API. It calls its same-origin local Flask server.
- Individual predictions live in memory until the page is cleared or closed. Printing produces a report from those completed in-memory responses.
- The browser does not include model identity/version in each result because the current inference response does not provide it.

## 4. Backend architecture

### 4.1 Flask service and inference layers

`app/server.py` starts a Flask development server bound to `127.0.0.1:5000`. It serves the static page, checks a locally configured researcher login, and exposes authenticated readiness and prediction routes. `app/inference.py` is the model adapter. It resolves the checkpoint path from `KOA_WEIGHTS` or the default `app/weights/best.pt` path. See the [backend development guide](backend-development.md) for route contracts and request validation.

The adapter loads the model lazily onto CPU and caches it in process memory after the first inference. The current application model is ConvNeXt-Tiny with a five-class soft-label head. It reads an image in grayscale, checks for a likely inversion, applies the research preprocessing pipeline, calculates class probabilities, selects the highest-probability grade, and creates a Grad-CAM heatmap.

```mermaid
flowchart TD
    HTTP[HTTP request] --> Route[Flask route in app/server.py]
    Route --> Check[Check image field and checkpoint path]
    Check -->|Missing image| E400[400 JSON error]
    Check -->|Checkpoint path missing| E503[503 JSON error]
    Check -->|Inputs present| Save[Save upload to OS temporary path]
    Save --> Adapter[app/inference.py]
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

The current app is a local research demo with one `.env`-configured researcher account. It has no user database, account management, queue, background worker, or multi-process model service. The Flask server runs with the development server and binds to loopback. This is appropriate for local exploration only.

Before exposing the service on a network, the design needs production serving, HTTPS with secure cookies, a deployment-grade rate limiter, structured logging that avoids image content, and an explicit retention policy. The current app already has local session authentication, route permission checks, a request size cap, image validation, and a process-local login throttle. Those local controls do not make it a hosted service.

## 5. Database and storage architecture

### 5.1 Current architecture — no database

There is no SQLite, PostgreSQL, or other database in the current project. The local application does not save prediction history. The browser holds the current session state in memory. Each upload is temporarily written by Flask, used for inference, and removed. The model stays in process memory.

The offline research workflow is separate. It reads an authorized dataset from a local or hosted research environment and writes checkpoints, metrics, predictions, tables, and figures to a filesystem results directory. These outputs are excluded from ordinary public Git tracking in the current tree. The public repository contains a placeholder directory and documentation, not the current generated experiment artifacts. Earlier tracked versions, if any, remain in commit history unless that history is separately rewritten.

```mermaid
flowchart LR
    BrowserState[Browser memory<br/>selected files and current results]
    TempFile[OS temp folder<br/>one request image]
    CheckpointDisk[Local model checkpoint<br/>configured path, excluded from current tree]
    ModelRAM[Flask process memory<br/>loaded checkpoint]
    Data[Research dataset<br/>local or authorized hosted storage]
    Out[Research outputs<br/>local results directory]
    Git[GitHub<br/>source and public documentation]

    BrowserState -->|request| TempFile
    TempFile -->|deleted after inference| ModelRAM
    CheckpointDisk -->|lazy load on first inference| ModelRAM
    ModelRAM -->|response only| BrowserState
    Data -->|training/evaluation| Out
    Git -. no raw data, checkpoint, or generated results .-> Data
    Git -.-> Out
```

### 5.2 Recommended decision for the current scope

Do not add a database to the current one-user local demo. A database would add setup and retention work without a current requirement to preserve prediction history. Continue to use browser memory for current results and filesystem outputs for offline research runs.

### 5.3 Optional local history design

If the user later requests persistent local prediction history, SQLite is a suitable first option for a single-user installation. Store metadata and result values only. Avoid storing X-ray bytes or patient identifiers in the database by default.

| Table | Example fields | Relationship and purpose |
| --- | --- | --- |
| `model_versions` | `id`, `architecture`, `task`, `loss`, `checkpoint_sha256`, `created_at` | Describes the checkpoint used for a result. |
| `analysis_batches` | `id`, `created_at`, `status`, `app_version` | Groups one user-submitted queue. |
| `predictions` | `id`, `batch_id`, `model_version_id`, `input_name`, `grade`, `probabilities_json`, `oa_probability`, `inverted`, `status`, `created_at` | Stores result metadata and probability values. `batch_id` and `model_version_id` are foreign keys. |

The local image should remain temporary unless a separate retention setting and user action explicitly request saving it. A delete-history action and a documented retention default would be required with persistence.

Optional local-history relationship diagram. These tables are a future proposal only and are not part of the current application.

```mermaid
erDiagram
    MODEL_VERSIONS ||--o{ PREDICTIONS : used_by
    ANALYSIS_BATCHES ||--o{ PREDICTIONS : contains

    MODEL_VERSIONS {
        string id PK
        string architecture
        string task
        string loss
        string checkpoint_sha256
        datetime created_at
    }
    ANALYSIS_BATCHES {
        string id PK
        string status
        string app_version
        datetime created_at
    }
    PREDICTIONS {
        string id PK
        string batch_id FK
        string model_version_id FK
        string input_name
        int grade
        json probabilities
        float oa_probability
        boolean inverted
        string status
        datetime created_at
    }
```

### 5.4 Optional hosted-service design

If a future approved scope requires multiple users or shared history, use PostgreSQL for identities, model versions, batches, and prediction metadata, plus private object storage for any retained images. Enforce user-level authorization, encryption in transit and at rest, least-privilege service credentials, audit events, retention limits, backups, and deletion handling. This hosted design is not implemented and must not be inferred from the current app.

## 6. API architecture

### 6.1 Current endpoints

| Method and path | Purpose | Request | Success response | Current errors |
| --- | --- | --- | --- | --- |
| `GET /` | Serve the static application page. | No body. | `index.html`. | Flask static-file error if the file is unavailable. |
| `GET /auth/status` | Report local sign-in configuration and session state. | No body. | JSON with `configured`, `authenticated`, and `role`. | `200`; the UI displays setup guidance if auth is not configured. |
| `POST /login` | Create a researcher session. | JSON with `username` and `password`. | JSON with `authenticated` and `role`. | `400` missing fields, `401` invalid credentials, `429` rate-limited, `503` missing or invalid auth config. |
| `POST /logout` | Clear the local session. | No body. | `{"authenticated": false}`. | `200`. |
| `GET /status` | Report checkpoint file availability. | No body; requires `analyze`. | JSON such as `{"ready": true}`. | `401` unauthenticated, `403` missing permission. `ready` checks file existence only and does not prove the checkpoint can be loaded. |
| `POST /predict` | Analyze one image. | `multipart/form-data` with field `image`; requires `analyze`. | JSON shown below. | `400` missing image, `413` too large, `415` unsupported type, `422` invalid decoded image, `500` inference failure, or `503` unconfigured authentication. |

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
    Flask-->>UI: {ready: boolean}
    loop Each selected image, sequentially
        UI->>Flask: POST /predict multipart image
        Flask->>Disk: Save temporary upload
        Flask->>Adapter: predict(temp path)
        Adapter->>Model: preprocess and infer
        Model-->>Adapter: probabilities and heatmap
        Adapter-->>Flask: encoded images and inference values
        Flask->>Disk: Delete temporary upload
        Flask-->>UI: JSON result or error
    end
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

## 8. Security, privacy, and reliability boundaries

- The current server binds to `127.0.0.1`, and the app is intended for local research use.
- Uploads are written to a temporary path and removed after inference. The code does not persist prediction history.
- The current working tree excludes raw datasets, checkpoint files, and generated results. Earlier public commits include tracked checkpoint and research-result versions. Ignore rules and later deletion commits do not remove those versions from public Git history.
- The interface disclaimer communicates that output is not a diagnosis. Model explanation maps are not validated clinical findings.
- A hosted service would need a new deployment threat model, access controls, image handling policy, logging/retention rules, and production operations plan before implementation.

## 9. Architecture decisions and open questions

| Decision | Current answer | Revisit when |
| --- | --- | --- |
| Frontend framework | Static HTML/CSS/JavaScript, no build step. | A confirmed need for complex multi-page state or a maintained component system appears. |
| Backend | Flask local service. | Hosting, concurrent users, or production operations are approved. |
| Database | None. Browser memory for live session; filesystem for offline research artifacts. | User asks for durable history, shared users, or a workflow that requires querying prior analyses. |
| Model serving | One lazy-loaded process-local model from a configured checkpoint. | Measured throughput or hardware requirements need a separate inference service. |
| API transport | Same-origin JSON API with base64 PNG outputs. | Larger payloads, batch throughput, or external clients justify a versioned binary/URL response contract. |
| Deployment boundary | Localhost only. | A network-accessible deployment is explicitly approved and security controls are designed. |

## 10. Source files

- Frontend: `app/static/index.html`
- API and local server: `app/server.py`
- Model loading and inference: `app/inference.py`
- Training configuration and mappings: `src/knee_oa_xai/config.py`
- Data preparation: `src/knee_oa_xai/data.py` and `integrity.py`
- Models and objectives: `src/knee_oa_xai/models.py` and `losses.py`
- Training and experiment orchestration: `src/knee_oa_xai/train.py` and `run_all.py`
- Metrics and summary generation: `src/knee_oa_xai/metrics.py` and `aggregate.py`
- External evaluation and explainability: `src/knee_oa_xai/external.py`, `xai.py`, and `roi_tools.py`
