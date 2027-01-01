<p align="center">
  <img src="assets/project-banner.svg" alt="Knee Osteoarthritis Grading: explainable deep learning research project" width="100%">
</p>

<p align="center">
  <strong>Research code and reproducible experiment outputs for five-class knee osteoarthritis grading from X-ray images.</strong><br>
  CNN and Transformer comparison · Ordinal-learning objectives · Explainable AI
</p>

> **Academic research prototype only.** This project is not a medical device. Its output is not a diagnosis and must not be used to guide treatment or clinical decisions.


## Live project website

**Public research showcase:** [Open the website](https://fatehabintasharraftamanna.github.io/KOA-Project/)

The GitHub Pages site is a static showcase for the project, methodology, reported held-out metrics, team, and research disclaimer. The static showcase does not accept X-ray images. Sign-in, analysis, and history open in the full-stack workspace when `KOA_WORKSPACE_URL` is configured; that workspace requires FastAPI and PostgreSQL. The Pages deployment workflow is [`.github/workflows/pages.yml`](.github/workflows/pages.yml).

## Project overview

This project contains Python code for five-class Kellgren–Lawrence (KL0–KL4) knee-radiograph research, plus a local full-stack inference interface. The research and model layer uses Python/PyTorch; the browser UI uses React and TypeScript; the API uses FastAPI; and account/history data uses SQLAlchemy/Alembic with SQLite for lightweight local development or PostgreSQL for hosted deployments.

The PyTorch source checkpoint is `app/weights/best.pt`; Docker deploys the converted low-memory ONNX model at `app/weights/best.onnx`. Both artifacts use Git LFS. The source dataset, image-level outputs, and generated research results are not included in this public snapshot. Install Git LFS and run `git lfs pull` after cloning to retrieve the checkpoint. The thesis and manuscript files supplied for public access are indexed in the [academic documentation](documentation/README.md). Dataset setup notes are in the [Kaggle guide](kaggle/KAGGLE_STEPS.md).

### Purpose and intended users

The project supports academic study of five ordered KL grades, reproducible comparison of image models and learning objectives, and research inspection of model explanations. Its intended users are researchers and students running authorized experiments, supervisors and reviewers inspecting methods and submitted documents, and developers demonstrating the local prototype. Patients and clinicians are not intended to use its predictions for care.

### Scope at a glance

| In scope | Outside the current scope |
| --- | --- |
| Dataset integrity and preprocessing workflows; CNN and Transformer training; ordinal and standard objectives; evaluation, statistical comparisons, XAI, and conditional ROI analysis. | Diagnosis, treatment or triage advice; claims of clinical validation; distribution of source X-ray data or unreviewed checkpoints; hosted multi-user clinical service. |
| Local React + TypeScript interface and FastAPI inference service with a compatible, authorized checkpoint, including KL probabilities and Grad-CAM display; separate researcher accounts and account-scoped history. | External patient-record integration or a production clinical deployment. |
| Public indexing of supplied thesis, manuscript, and reviewer-response documents. | Inferring a submission chronology from filenames alone. |

See the [requirements analysis](documentation/requirements-analysis.md) for the full feature inventory, current requirements, candidate additions, assumptions, and acceptance criteria.

### Project plan snapshot

The planning document describes integration and completion of the existing research codebase, not a greenfield build. Its proposed schedule begins after scope and data-access approval. Dates and effort are planning estimates, not commitments.

| Planning area | Current planning basis |
| --- | --- |
| Schedule | 16 working weeks: governance and data baseline (weeks 1–4), experiments (5–8), evaluation and explanations (9–12), app QA (13–14), reporting and release (15–16). |
| Gates | M0 governance; M1 data baseline; M2 reproducible baseline; M3 experiment comparison; M4 generalization and explanations; M5 local app verification; M6 research package. |
| Team | Supervisor/sponsor, research lead, ML/data engineer, data steward, domain reviewer, app/QA engineer, and research editor/reproducibility reviewer. Roles may overlap. |
| Effort | Approximately 82–141 person-days if roles are staffed separately. This excludes journal review and major new data collection. |
| Technology budget | USD 0 baseline assuming existing equipment and enough no-cost compute quota. A planning example for 100–300 paid T4 GPU-hours is USD 35–105 for GPU attachment only; machine, storage, network, region, and tax costs are extra. |

The timeline, milestones, risk register, technology plan, and budget assumptions are detailed in the [project plan](documentation/requirements-analysis.md#16-overall-project-plan).

## Project capabilities

- Train and evaluate CNN and Transformer image-classification backbones for ordered KL grades.
- Use standard and ordinal-learning losses implemented in the research code.
- Run dataset integrity checks and model evaluation workflows.
- Generate saliency explanations and optional ROI-localization analyses.
- Run a local React/FastAPI inference interface with individual researcher accounts and account-scoped history when a compatible checkpoint is configured.

## Testing and quality assurance

Python checks use pytest and HTTPX; browser checks use Playwright with axe-core. The full suite includes private backend/database repositories and requires the corresponding dependencies. See the [Testing and QA report](documentation/testing-and-qa.md) for commands and limits.

Security and performance validation, including data handling, access-control tests, response headers, Windows model-runtime limitations, and outstanding browser/performance benchmarks, is recorded in the [Security and Performance Validation report](documentation/security-performance-validation.md).

## Third-party integrations

The active external platforms are GitHub for public and private source repositories and Kaggle Notebooks for GPU-backed research runs. The demo's image analysis stays in the local FastAPI/PyTorch process; it does not send radiographs to an external AI provider. Email, payment, maps, and analytics integrations are not part of the current workflow. See the [third-party integration decisions and data-flow plan](documentation/third-party-integrations.md).

## System architecture

The project has an offline research pipeline and an optional local inference app. The diagrams below show the current implementation. The complete design and future options are in the [system architecture document](documentation/system-architecture.md).

### Frontend architecture

The frontend is a Vite-built React and TypeScript application styled with Tailwind CSS and project CSS. It checks local researcher sign-in, keeps selected files and prediction outputs in browser memory, and submits each image to the local API. Results include KL probabilities and Grad-CAM visualizations.

```mermaid
flowchart LR
    User[Researcher] --> Page[React + TypeScript UI<br/>frontend/]
    Page --> Upload[Image selection<br/>browse or drag and drop]
    Upload --> State[Browser state<br/>files, previews, results]
    Page --> AuthRequest[GET /api/auth/status]
    AuthRequest --> Login[Local sign-in gate]
    Login --> StatusRequest[GET /api/status]
    StatusRequest --> API[Same-origin FastAPI API]
    API --> Status[Readiness notice]
    State --> PredictRequest[POST /api/predict<br/>one file at a time]
    PredictRequest --> API
    API --> Results[Results table and image details]
    Results --> Explain[Probability bars and Grad-CAM overlay]
    Explain --> Print[Browser print report]
```

### Backend architecture

FastAPI handles local authentication, readiness, and prediction requests. A configured researcher session is required for `/api/status` and `/api/predict`. The inference adapter loads the configured ConvNeXt-Tiny checkpoint lazily on CPU. For each image it validates and preprocesses the upload, calculates five KL probabilities, creates Grad-CAM, returns JSON, and removes the temporary upload. See the [backend development guide](documentation/backend-development.md) for setup and API details.

```mermaid
flowchart TD
    Browser[React browser UI] --> Routes[FastAPI routes<br/>backend/server.py]
    Routes --> Auth[Registration, login, logout, password change, admin user access]
    Routes --> Guard[Signed session and analyze permission]
    Guard --> Status[GET /api/status<br/>checkpoint path check]
    Guard --> Predict[POST /api/predict<br/>one validated image]
    Predict --> Temp[Temporary upload file]
    Temp --> Adapter[Inference adapter<br/>backend/inference.py]
    Checkpoint[Local checkpoint<br/>KOA_WEIGHTS] --> Adapter
    Adapter --> Prep[Grayscale, inversion check,<br/>resize and normalization]
    Prep --> Model[ConvNeXt-Tiny<br/>five-class probabilities]
    Model --> CAM[Grad-CAM for predicted class]
    Model --> Response[JSON response with probabilities]
    CAM --> Response
    Response --> Browser
    Temp --> Cleanup[Remove temporary file]
```

### Database and storage architecture

The app stores hashed account credentials and per-account analysis summaries in the configured database. History includes batch timestamps/status, model label, item order, predicted KL grade, five class probabilities, OA probability, and inversion status. It does not store uploaded image bytes or original filenames. Browser results stay in memory for the current page session; stored summaries can be read from the authenticated `/api/history` API and deleted by batch. Each uploaded image is temporarily written for inference and then deleted. The separate research workflow reads an authorized dataset and writes runs, checkpoints, metrics, and figures to a local `results/` directory.

The FastAPI service and PostgreSQL implementation are maintained in separate private repositories: [backend](https://github.com/fatehabintasharraftamanna/KOA_Project_team_fixed_backend) and [database](https://github.com/fatehabintasharraftamanna/KOA_Project_team_fixed_database). The matching local folders are ignored by this public repository. Users with access can clone both repositories into the project root before starting the local app. PostgreSQL runs through the root `docker-compose.yml` for local development; database files remain in a local Docker volume and are not committed.

```mermaid
flowchart LR
    BrowserMemory[Browser memory<br/>current session results]
    API[Local FastAPI API]
    History[Private PostgreSQL history]
    TempFile[OS temporary file<br/>one uploaded image]
    Checkpoint[Local checkpoint<br/>configured by KOA_WEIGHTS]
    ModelMemory[FastAPI process memory<br/>loaded model]
    Dataset[Authorized research dataset<br/>local or hosted workspace]
    CLI[Offline research scripts]
    Results[Local results directory<br/>runs, tables, figures]
    GitHub[GitHub current tree<br/>code and public documents]

    BrowserMemory -->|authenticated request| API
    API -->|batch and prediction summaries| History
    History -->|authenticated history query| API
    API --> TempFile
    TempFile -->|read for inference then delete| ModelMemory
    Checkpoint -->|loaded at first inference| ModelMemory
    ModelMemory -->|prediction response| API
    API --> BrowserMemory
    Dataset --> CLI
    CLI --> Results
    GitHub -. excludes source data and generated outputs .-> Dataset
    GitHub -.-> Results
```

The SQLAlchemy models, Alembic migrations, and PostgreSQL history APIs are stored in the separate database repository. See [backend architecture](https://github.com/fatehabintasharraftamanna/KOA_Project_team_fixed_backend/blob/main/ARCHITECTURE.md) and [database architecture](https://github.com/fatehabintasharraftamanna/KOA_Project_team_fixed_database/blob/main/ARCHITECTURE.md) for the folder-level diagrams. Local database backups remain private and ignored. The app stores minimized prediction summaries only, not radiographs or original filenames.

### API architecture

The React browser and FastAPI server use same-origin `/api` JSON and multipart routes. Sign-in, model readiness, batch creation, image predictions, batch completion, history refresh, and history deletion are connected. The [API Integration guide](documentation/api-integration.md) documents endpoint contracts, error responses, and data flow. The current API endpoints are:

| Endpoint | Purpose | Current behavior |
| --- | --- | --- |
| `GET /api/healthz` | Liveness probe. | Public minimal `{"status":"ok"}` response. |
| `GET /api/readyz` | Readiness probe. | Public PostgreSQL query and checkpoint availability checks; returns `503` when either is unavailable. Does not load the model. |
| `GET /api/auth/status`, `POST /api/register`, `POST /api/login`, `POST /api/logout`, `POST /api/account/password` | Create and manage individual researcher accounts and signed sessions. | Registration is controlled by `KOA_ALLOW_REGISTRATION`; bootstrap administrator credentials are configured locally. |
| `POST /api/analysis-batches`, `POST /api/analysis-batches/<id>/complete` | Open and finalize one analysis batch. | Saves batch status and expected/failure counts without recording image names or image content. |
| `GET /api/history`, `GET /api/history/summary`, `DELETE /api/history/<id>` | Read, aggregate, or delete local prediction summaries. | Session-protected; `GET` returns up to 100 batches, summary groups counts by KL grade, and `DELETE` removes a batch and its prediction rows. |
| `GET /api/status` | Check checkpoint availability. | Requires a signed-in researcher and returns `{"ready": true/false}` based on whether the configured file exists. |
| `POST /api/predict` | Analyze one image. | Requires a signed-in researcher, validates a JPG/PNG upload up to 20 MiB, and returns the predicted grade, five probabilities, OA probability, inversion flag, and base64 PNG data for processed and Grad-CAM images. |

```mermaid
sequenceDiagram
    actor User
    participant UI as Browser UI
    participant API as FastAPI service
    participant Temp as Temporary file
    participant Infer as Inference adapter
    participant Model as Model and Grad-CAM

    User->>UI: Select up to 10 JPG/PNG images
    UI->>API: GET /api/status
    API-->>UI: {ready, history_enabled}
    UI->>API: POST /analysis-batches
    API-->>UI: batch UUID
    loop Each selected image, sequentially
        UI->>API: POST /api/predict with image, batch UUID, item index
        API->>Temp: Save uploaded image
        API->>Infer: Run prediction using temp path
        Infer->>Model: Preprocess, classify, explain
        Model-->>Infer: Probabilities and heatmap
        Infer-->>API: Result values and encoded PNGs
        API->>Temp: Delete temporary upload
        API-->>UI: JSON result or error
    end
    UI->>API: POST /analysis-batches/{id}/complete
    UI-->>User: Results and per-image details
```

Missing image fields return `400`; oversized or unsupported uploads return `413`/`415`, and invalid decoded images return `422`. The local app binds to `127.0.0.1`; hosting it would require production serving, HTTPS, deployment-grade throttling, and a separate security and deployment design. API schema versioning and model identifiers are not implemented.

## Technologies

- **Python 3.11–3.13 (recommended)**, **PyTorch**, **torchvision**, and **timm**
- **NumPy**, **pandas**, **SciPy**, **scikit-learn**, **scikit-image**, **OpenCV**, and **Matplotlib**
- **pytorch-grad-cam** and **LIME**
- **FastAPI + Pydantic** for the local API; **React + TypeScript + Vite** for the browser UI
- **Tailwind CSS**, **Lucide React**, and project CSS for UI styling and icons
- **PostgreSQL + SQLAlchemy + Alembic** for local analysis history
- **Playwright + axe-core** for browser and accessibility checks

Python dependencies are maintained in [`requirements.txt`](requirements.txt), [`requirements-research.txt`](requirements-research.txt), and [`requirements-app.txt`](requirements-app.txt). Frontend dependencies and scripts are in [`frontend/package.json`](frontend/package.json).

## Development environment setup

The [Development Environment Setup guide](documentation/development-environment-setup.md) covers GitHub cloning and branches, Git LFS, Python and Node setup, Docker Compose PostgreSQL, `.env` account/model/database configuration, migrations, tests, and project structure. `.env.example` is the tracked template; the real `.env`, database volume, source datasets, and generated results are excluded from Git. The selected inference checkpoint is tracked with Git LFS.

The [Deployment and Hosting Plan](documentation/deployment-hosting.md) documents the Docker-based local setup and the separate static GitHub Pages showcase. Full hosted inference remains gated on deployment-grade runtime, privacy, and security review.

The [Monitoring and Maintenance guide](documentation/monitoring-maintenance.md) documents `/api/healthz` and `/api/readyz`, PostgreSQL backup/restore procedure, update and bug-fix workflow, and current operational limits.

### Technology stack selection

The project now uses the adopted stack described in the [Technology Stack Selection Report](documentation/technology-stack-selection.md):

| Layer | Implemented now | Selection |
| --- | --- | --- |
| Frontend | React + TypeScript + Vite + Tailwind CSS | Typed component UI and API client, built locally by Vite. |
| Backend | Python + FastAPI + Pydantic + OpenCV/PyTorch | Python API and inference stay in one process. |
| Database | PostgreSQL + SQLAlchemy + Alembic | Relational prediction summaries and versioned migrations. |

Figma/FigJam remain design tools and are not code dependencies. The broader [requirements analysis and project plan](documentation/requirements-analysis.md) also records the project’s research technology and compute plan.

## Model architectures

The research code constructs these backbones through `timm`:

| Family | Backbone | Architecture summary |
| --- | --- | --- |
| CNN | ResNet-50 | Residual convolutional network |
| CNN | DenseNet-121 | Densely connected convolutional network |
| CNN | EfficientNet-B3 | Compound-scaled convolutional network |
| CNN | ConvNeXt-Tiny | Modernized convolutional network |
| Transformer | Swin-T | Hierarchical vision Transformer using shifted-window attention |

The task uses 224 × 224 preprocessed grayscale radiographs replicated across three channels and ImageNet-style normalization. Training preprocessing includes percentile clipping and CLAHE; see [`data.py`](src/knee_oa_xai/data.py) and [`train.py`](src/knee_oa_xai/train.py).

The loss implementations include cross-entropy, class-weighted cross-entropy, Chen ordinal loss, CORAL, and Gaussian soft labels. The experiment entry point is [`run_all.py`](src/knee_oa_xai/run_all.py).

## Explainable AI methodology

The XAI code includes Grad-CAM, Grad-CAM++, Score-CAM, and LIME workflows. Optional analyses include explanation agreement, faithfulness diagnostics, weight-randomization checks, and ROI localization when reviewed annotations are available. See [`xai.py`](src/knee_oa_xai/xai.py). Per-image explanations and generated reports are not included in this public snapshot.

## UI/UX and accessibility

The local analyzer uses a single-page flow: understand the research tool, check model readiness, select and review images, analyze them, inspect per-image probabilities and Grad-CAM, then print a report. The interface supports responsive layouts, keyboard-operable upload, visible focus, screen-reader status feedback, previews and removal, a batch progress bar, success/partial-error feedback, selectable result details, readable probability values, reduced-motion preferences, and a persistent research-only disclaimer. Its checkpoint notice links users to `.env.example` setup guidance.

The [UI/UX Design Review and Improvement Record](documentation/ui-ux-design.md) maps the supplied checklist to the implemented page, records the current flow and provisional user needs, and separates completed refinements from follow-up work. Participant research, a Figma prototype, formal WCAG contrast audit, and device-based usability testing have not been completed or claimed.

The [UI Design System and Developer Handoff](documentation/ui-design-specification.md) documents the current React interface, color tokens, responsive layout, component states, accessibility expectations, and design-tool handoff. Figma is recommended, but no Figma project is included.

The [UX Validation Report](documentation/ux-validation-report.md) records the passing sign-in accessibility check and the remaining manual review.

## Repository structure

```text
.
??? .vscode/                 VS Code settings, launch profiles, extension suggestions
+-- app/                     Public static UI assets
??? assets/                  Original README project banner
??? datasets/                Local dataset location; source images are not included
??? documentation/           Planning, architecture, thesis, and manuscript files
?   ??? README.md             Index of supplied academic documents
?   ??? requirements-analysis.md
?   ??? system-architecture.md
?   ??? technology-stack-selection.md
?   ??? ui-ux-design.md
?   ??? ui-design-specification.md
?   ??? development-environment-setup.md
?   ??? ux-validation-report.md
?   ??? thesis/
?   ??? research-papers/
?   ??? course-syllabus/
?   ??? references/
?   ??? supplementary-materials/
??? kaggle/                  GPU notebook and training instructions
??? scripts/                 Additional paper statistics
?   ??? migrate_database.py  Apply pending PostgreSQL Alembic migrations
?   ??? migrate_sqlite_history_to_postgres.py  Import existing private SQLite history
?   ??? backup_postgres_db.py Create and verify a PostgreSQL backup
+-- backend/                 Private FastAPI service and inference adapter (separate repository)
+-- database/                Private SQLAlchemy models and Alembic migrations (separate repository)
??? src/knee_oa_xai/         Research, training, evaluation, and XAI code
+-- tests/                   Public research tests
??? requirements.txt         Full research dependencies
??? requirements-research.txt Research dependency subset
??? requirements-app.txt     Demo application dependencies
??? requirements-dev.txt     Full dependencies plus pytest
??? .env.example             Local checkpoint path template
??? START_APP.bat            Windows demo launcher
```

The dataset is not stored in this repository. Expected layout:

```text
<dataset>/
??? train/{0,1,2,3,4}/
??? val/{0,1,2,3,4}/
??? test/{0,1,2,3,4}/
```

## Installation and execution

Use Python 3.11–3.13 for the documented setup. From the repository root on Windows:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
```

On macOS/Linux, use `python3.13 -m venv .venv` and `.venv/bin/python -m pip install -r requirements-dev.txt`. For the local app only, install `requirements-app.txt`; the Windows launcher does this automatically. Research-only dependencies are listed in `requirements-research.txt`. See the [installation guide](documentation/development-environment-setup.md) for `.env`, VS Code, GitHub, test, dataset, and PyTorch notes, and the [User Guide](documentation/user-guide.md) for sign-in, image analysis, history, and troubleshooting.

The public snapshot contains the selected inference checkpoint through Git LFS, but not the private backend/database code or source dataset. Install Git LFS and run `git lfs pull` from the project root if the checkpoint is still a pointer file. To run the optional app, clone the two private repositories into this project root (GitHub access is required):

```powershell
git clone https://github.com/fatehabintasharraftamanna/KOA_Project_team_fixed_backend.git backend
git clone https://github.com/fatehabintasharraftamanna/KOA_Project_team_fixed_database.git database
```

The checkpoint is configured at `app/weights/best.pt` by default. Set `KOA_WEIGHTS` only when you need to use another authorized compatible checkpoint (see below).

### Run the local full-stack app

On Windows, run `START_APP.bat`. It starts PostgreSQL through Docker Compose, the React/Vite frontend, and FastAPI. For manual startup, copy `.env.example` to `.env`, set a bootstrap administrator password hash and a long session secret, enable registration for local researcher accounts, and set the model path. Keep the API command running in terminal 1, then run the frontend commands from terminal 2:

```powershell
docker compose up -d postgres
.\.venv\Scripts\python.exe -m uvicorn backend.server:app --reload --host 127.0.0.1 --port 8000
npm --prefix frontend install
npm --prefix frontend run dev
```

On macOS/Linux, use the equivalent `.venv/bin/python -m uvicorn backend.server:app --reload --host 127.0.0.1 --port 8000` and `npm --prefix frontend run dev` commands.

Open [http://127.0.0.1:5173](http://127.0.0.1:5173) and create a researcher account when local registration is enabled, or sign in with a configured account. Histories are scoped to each account. The app accepts a supported knee X-ray and returns the five KL probabilities, the KL2-or-higher probability, and a Grad-CAM overlay when the checkpoint runtime is available. Authentication setup commands and API details are in the [backend development guide](documentation/backend-development.md).

For a user-facing walkthrough of upload, result interpretation, local history, sign-out, and common setup messages, see the [User Guide](documentation/user-guide.md). Developers can use the [API Integration reference](documentation/api-integration.md) for request examples and error responses.

The default checkpoint path is `app/weights/best.pt`, stored in Git LFS. Copy `.env.example` to `.env` and set the researcher username, password hash, and session secret. The default `KOA_WEIGHTS` path already points to the included checkpoint. PowerShell environment variables also work for the model path:

```powershell
$env:KOA_WEIGHTS = "C:\path\to\authorized\best.pt"
.\.venv\Scripts\python.exe -m uvicorn backend.server:app --host 127.0.0.1 --port 8000
```

On macOS/Linux:

```text
KOA_WEIGHTS=/path/to/authorized/best.pt .venv/bin/python -m uvicorn backend.server:app --host 127.0.0.1 --port 8000
```

Keep `.env` private; it is ignored by Git. Without configured sign-in, the page shows setup guidance and prediction routes remain locked. Without a checkpoint, the signed-in page shows that predictions are unavailable.

### Reproduce research workflows

Training requires the dataset and is intended for a GPU-backed environment such as Kaggle. Example commands from the repository root:

```text
python src/knee_oa_xai/integrity.py --data DATA --out results
python src/knee_oa_xai/run_all.py --data DATA --out results --stage 1
python src/knee_oa_xai/run_all.py --data DATA --out results --stage 2
python src/knee_oa_xai/aggregate.py --out results
python src/knee_oa_xai/xai.py --data DATA --out results
```

Generated research outputs are written under `results/`, which is excluded from Git pending privacy and redistribution review. Full options, Kaggle setup, and ROI annotation instructions are in the [Kaggle guide](kaggle/KAGGLE_STEPS.md).

### Tests

Run the existing focused tests from the repository root:

```text
python -m pytest tests
```

## Application screenshots

**Pending:** genuine screenshots of the running application are not currently included. Screenshots will be added only after capture from the actual application, with any patient-identifying information excluded.

## Limitations and future research

- The source dataset and generated research outputs are not distributed in this snapshot. The selected inference checkpoint is included through Git LFS.
- Performance on independent hospitals, scanners, and populations has not been established by this software release.
- XAI maps are model explanations, not clinical evidence or validated anatomical findings. ROI localization requires reviewed annotations.
- Reproducing research workflows requires authorized dataset access and suitable compute.

Future work could include independent multi-site validation, calibration and subgroup analysis, stronger data-shift evaluation, and carefully reviewed ROI studies. These are directions for further research, not completed findings.

## Academic Documentation

See the [project documentation index](documentation/README.md) for the supplied thesis, manuscript, and reviewer-response files, plus links to planning documents. The [requirements analysis and project plan](documentation/requirements-analysis.md) records the project purpose, scope, features, schedule, team roles, risks, and technology budget. The [system architecture design](documentation/system-architecture.md) explains the frontend, backend, storage, API, and research pipeline.

The architecture diagrams in this README show the current frontend, backend, storage, and API flows. The detailed architecture document includes component responsibilities, data flows, current limits, and security considerations. PostgreSQL keeps prediction summaries; it does not store uploaded X-rays or filenames.

## Academic and medical-use disclaimer

This repository is for research and educational use. It is not a medical device, has not been established here as clinically validated, and must not be used for diagnosis, treatment, triage, or other patient-care decisions. Consult qualified healthcare professionals for medical concerns.

## Project credits and contributions

Individual contributor and supervisor names are omitted pending publication consent. No publication status or individual contribution breakdown is asserted by this README.

Issues and pull requests may be used for corrections or improvements. Please include the affected workflow, validation performed, and any impact on research methodology or reported results.

## License

No license is currently specified for this repository. Public availability should not be taken as permission to reuse or redistribute its code, documents, or model weights; confirm applicable rights with the project owners.

## Open the project website

[Open the KOA project website](https://fatehabintasharraftamanna.github.io/KOA-Project/)

