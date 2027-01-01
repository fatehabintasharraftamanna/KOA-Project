# Third-Party Integrations and Data Flow

The active external platforms are GitHub for public/private source history and Kaggle Notebooks for GPU-backed research runs. The local web app uses a React/Vite browser client, FastAPI, local PyTorch/OpenCV inference, and PostgreSQL. It does not send radiographs to an external AI provider.

```mermaid
flowchart LR
    Browser[React + TypeScript] -->|same-origin /api| API[Local FastAPI]
    API -->|temporary image processing| Model[PyTorch + OpenCV]
    API -->|summary records only| DB[(Local PostgreSQL)]
    Research[Python research pipeline] --> Kaggle[Kaggle Notebooks, when used]
    Research --> GitHub[GitHub source repositories]
    API -. no image transfer .-> ExternalAI[External AI provider]
    API -. no current integration .-> Telemetry[External analytics/telemetry]
```

| Integration | Status | Data and boundary |
| --- | --- | --- |
| React/Vite frontend | Local software dependency | Browser requests go to the same-origin FastAPI `/api` routes through Vite's development proxy or the built app. |
| PostgreSQL | Local Docker service by default | Stores private owner-scoped prediction summaries, not raw radiographs or original filenames. |
| PyTorch/OpenCV inference | Local Python runtime | Receives temporary uploads, produces probabilities and visual explanation data, and removes the temporary file after the request. |
| GitHub | Active source hosting | Root public repository and separate private backend/database repositories. The selected inference checkpoint is distributed via Git LFS. Secrets, source datasets, DB backups, and patient-level outputs stay out of Git. |
| Kaggle | Research workflow | Used only for authorized GPU-backed training or evaluation when data access and platform rules permit. |
| External AI, email, payment, maps, analytics | Not configured | No radiograph or prediction-summary transfer is implemented. |

Any hosted service or telemetry provider requires a separate privacy, access, retention, and security review before activation.
