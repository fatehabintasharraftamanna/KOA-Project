# Third-Party Integrations

## Decision summary

The project has two existing external platform touchpoints: GitHub for source/document versioning and Kaggle Notebooks for GPU-backed research runs. The optional image-analysis web app itself uses only the local Flask API, local PyTorch inference, and a local SQLite history store. It does not send radiographs to an external AI provider.

Email, payment processing, maps, hosted AI APIs, and external analytics are not connected. They do not solve a current project requirement, and adding them would expand operating cost, account/security work, and data-sharing risk. The integration boundary below records what is in use and the gate for any later service.

## Integration boundary

```mermaid
flowchart LR
    Dev[Researcher / developer] -->|source and public documentation| GH[GitHub public project]
    Dev -->|private service source| GHP[GitHub private backend and database repositories]
    Research[Researcher] -->|authorized notebook and dataset input| Kaggle[Kaggle Notebook]
    Kaggle -->|training, evaluation, XAI outputs| Work[Notebook working storage]
    Work -->|reviewed artifacts only| Local[Approved local research storage]
    Browser[Local browser UI] -->|same-origin requests| Flask[Local Flask API]
    Flask -->|in-process PyTorch inference| Model[Local checkpoint and model]
    Flask -->|prediction summaries only| SQLite[Local SQLite]
    Flask -. no image request .-> ExternalAI[External AI provider]
    Flask -. no current integration .-> Email[Email / payment / maps]
```

## Current integrations

| Service or boundary | Status | Data flow and purpose | Control |
| --- | --- | --- | --- |
| GitHub | Active | Public repository contains reviewed code and documentation. Backend and database implementation live in separate private repositories. | Keep secrets, weights, raw datasets, and private outputs out of the public repository. Private repositories require explicit GitHub access. |
| Kaggle Notebooks | Active research workflow | The existing notebook and setup guide run the Python training, evaluation, and XAI pipeline with a mounted dataset and notebook working directory. | Use only a dataset the account is authorized to access. Keep Kaggle tokens out of Git and notebook output. Review artifacts and sharing settings before publishing or exporting. |
| Local PyTorch model | Active; not third-party | The local Flask process loads a compatible checkpoint and computes KL probabilities and Grad-CAM. | Image uploads are sent to the same-origin local API, held in a temporary file during inference, then removed. The local database stores summary values, not image bytes or original names. |
| External email, payment, maps, analytics, or AI APIs | Not connected | No current user journey needs these services. | Do not add SDKs, keys, network calls, or third-party transfer until a concrete requirement and data-flow review exist. |

The Kaggle workflow is described in [`kaggle/KAGGLE_STEPS.md`](../kaggle/KAGGLE_STEPS.md). The local browser/API contract and image handling are in [API Integration](api-integration.md).

## Candidate services and adoption gates

| Candidate | Current decision | Add only when |
| --- | --- | --- |
| Email provider | Defer. The app has a single locally configured researcher account and no account recovery, invitation, or notification workflow. | A real user workflow needs transactional messages; select a provider, verify sender/domain, define message content and retention, and store credentials in the deployment secret manager. |
| Payment gateway | Not applicable. This is a research prototype with no paid workflow or product checkout. | A separately approved paid product scope defines merchant, transaction, refund, tax, and support responsibilities. |
| Maps/geocoding | Not applicable. The app has no location feature or location-bearing data model. | An approved study workflow requires a specific map-based research task and a privacy review for location data. |
| Hosted AI / vision API | Defer. Local PyTorch already performs the project's image classification and explanation. | A measured technical need cannot be met locally, the dataset owner permits transfer, image de-identification is verified, the provider's retention and processing terms are reviewed, and a no-upload fallback is defined. Never send an image just to add a generic AI feature. |
| External telemetry or error monitoring | Defer. The app is localhost-only and has no production operator. | A reviewed hosted deployment needs monitoring; redact request bodies, filenames, credentials, image payloads, and user identifiers before any event is transmitted. |

## Integration implementation rules

1. Keep all current browser requests same-origin. Do not enable CORS for a speculative future client.
2. Do not place API keys in frontend JavaScript, source files, notebook outputs, `.env.example`, or public Git history. Keep local credentials in ignored environment files and hosted credentials in a deployment secret manager.
3. Make external calls opt-in, bounded by timeouts, and explicit about failure behavior. The current local inference path must not depend on an external service.
4. Before transmitting a dataset or image to a provider, check access rights, de-identification, provider processing/retention, region, and deletion requirements with the data owner and project supervisor.
5. Record provider, purpose, data fields, retention, failure behavior, owner, and removal procedure in this document when an integration is approved.

## Setup

No new runtime dependency or API key is required for the existing integrations. Follow the Kaggle notebook instructions for hosted research runs and the public/private GitHub repository setup in the root README. This report does not claim that email, payments, maps, analytics, or hosted AI calls have been implemented.

## References

- [Kaggle Notebooks documentation](https://www.kaggle.com/docs/notebooks) - hosted notebook environment, versions, and working workflow.
- [Kaggle Datasets documentation](https://www.kaggle.com/docs/datasets) - dataset source and sharing controls.
