# Knee Osteoarthritis Grading Project Requirements Analysis

## 1. Purpose

This project is an academic research prototype for studying automated grading of knee osteoarthritis from knee X-ray images. Its research pipeline supports controlled comparisons of image-classification backbones and learning objectives for the ordered Kellgren–Lawrence (KL0–KL4) grades. It also provides model explanation workflows and an optional local interface for examining predictions.

The project is intended to make the research workflow easier to reproduce, inspect, and discuss. It is not intended to make clinical decisions.

## 2. Intended users

| User group | What they need from the project |
| --- | --- |
| Academic researchers and students | Prepare authorized datasets, train and evaluate models, compare experiments, and reproduce reported workflows. |
| Supervisors, reviewers, and research collaborators | Understand the project scope, inspect methods and outputs, and access the thesis and manuscript versions in the documentation index. |
| Developers demonstrating the local prototype | Run the React + FastAPI interface with a compatible, authorized model checkpoint and inspect predictions and Grad-CAM visualizations. |

Patients and clinicians are not intended users of the predictions for care. The available implementation is a research prototype and has not been established as clinically validated.

## 3. Problems the project addresses

1. **Reproducibility across experiments.** Comparing model backbones and loss functions requires a consistent training, evaluation, and aggregation workflow.
2. **Ordered severity labels.** KL grades have an order, so the research code needs to support five-class grading and objectives that can account for that order.
3. **Limited visibility into model behavior.** Aggregate metrics alone do not show which image regions influenced an individual prediction. The project includes Grad-CAM and other explanation workflows for research inspection.
4. **Difficult local demonstration.** Researchers need a simple way to submit supported X-ray images to a locally configured checkpoint and inspect its probabilities and heatmap.
5. **Scattered project materials.** Research code, setup guidance, thesis files, manuscript revisions, and reviewer materials need a clear repository structure and index.

## 4. Scope

### In scope

- Five-class KL0–KL4 image classification research.
- Dataset integrity checks and documented dataset setup expectations.
- Training and evaluation of the supported CNN and Transformer backbones and learning objectives.
- Metric aggregation and explainability workflows, including Grad-CAM and optional ROI analyses when reviewed annotations are available.
- A local React + TypeScript interface and FastAPI service for image inference with a compatible checkpoint.
- Public indexing of the supplied thesis, manuscript, and reviewer-response files.

### Out of scope

- Medical diagnosis, treatment recommendations, triage, or patient-care decisions.
- Claims of clinical validation or performance across hospitals and populations beyond the evidence recorded by the research.
- Distribution of source X-ray datasets or model weights in the public repository.
- A hosted multi-user clinical service. The current interface is designed for local inference.

## 5. Functional requirements

| ID | Requirement | Basis or status |
| --- | --- | --- |
| FR-01 | The research workflow shall support five ordered KL classes, KL0 through KL4. | Implemented in project configuration and documentation. |
| FR-02 | The research code shall support the documented model backbones and training objectives so experiments can be compared. | Implemented in the training and model code. |
| FR-03 | The project shall provide dataset integrity, evaluation, aggregation, and explainability workflows. | Implemented as research scripts and modules. |
| FR-04 | The local application shall report whether a compatible checkpoint is available. | Implemented by the `/api/status` endpoint and interface. |
| FR-05 | When a compatible checkpoint is available, the local application shall accept up to 10 JPG or PNG images and return the five class probabilities, the predicted grade, the KL2-or-higher probability, and a Grad-CAM heatmap. | Implemented by the current React interface and `/api/predict` endpoint. |
| FR-06 | The result interface shall let a user inspect per-image details and save a printable report. | Implemented in the current interface. |
| FR-07 | The repository shall provide an index linking to the supplied thesis, manuscript, and response-to-reviewers files while preserving their source filenames. | Implemented in `documentation/README.md`. |
| FR-08 | The local analysis API shall require a locally configured researcher account with an explicit `analyze` permission. | Implemented with signed FastAPI sessions; account values stay in ignored `.env`. |
| FR-09 | The server shall reject unsupported, oversized, malformed, or unbounded image uploads and remove temporary upload files after inference. | Implemented with a request limit, extension/MIME checks, Pillow validation, and cleanup. |
| FR-10 | The local app shall store and expose prediction summaries by analysis batch without persisting uploaded images or filenames. | Implemented using private PostgreSQL, SQLAlchemy, Alembic migrations, and authenticated history endpoints. |

## 6. Quality requirements

| ID | Requirement | Acceptance evidence |
| --- | --- | --- |
| QR-01 | Research runs shall expose their configuration and produce evaluation outputs that can be reviewed. | Run configuration and output files are documented by the research workflow. |
| QR-02 | The inference interface shall make model readiness, progress, errors, predicted grade, probabilities, and explanation views understandable. | Visible status messages, result table, probability display, and heatmap controls. |
| QR-03 | The default inference checkpoint shall be versioned through Git LFS at `app/weights/best.pt`, with `KOA_WEIGHTS` available for authorized compatible overrides. | The selected app checkpoint is tracked through Git LFS; raw datasets and outputs remain separate. |
| QR-04 | Public repository contents shall exclude raw datasets, local environment files, and generated research outputs unless separately reviewed for sharing. | Repository ignore rules and documentation. |
| QR-05 | Research limitations and non-clinical use shall be communicated wherever the project or inference interface is described. | README and app disclaimer. |
| QR-06 | Local credentials and session secrets shall not be committed to the public repository. | `.env` is ignored; `.env.example` contains blank secret values and setup instructions. |

## 7. Constraints and dependencies

- Source datasets are not included. Users need authorized access and must provide data in the documented layout.
- The selected inference checkpoint is included through Git LFS at `app/weights/best.pt`. Local prediction can use that default or another compatible checkpoint configured through `KOA_WEIGHTS`; source training data remains separate.
- Training and full research workflows may require GPU-backed compute and the research dependencies.
- The inference interface runs through the local FastAPI application and uses the configured model checkpoint.
- X-ray files accepted by the current interface are JPG and PNG, with a maximum of 10 images per request batch.
- The repository has no declared software license. Public visibility does not grant reuse rights beyond any applicable permissions.

## 8. Assumptions and open questions

This analysis uses the current repository, application behavior, and documentation as its evidence. It does not include interviews or formal approval from external users.

- Dataset access, data-use permissions, and checkpoint provenance are handled by the researcher running the workflow.
- The supplied document filenames are preserved as given. Their names alone are not used to infer a complete submission chronology.
- Researcher registration and account-scoped analysis history are implemented when `KOA_ALLOW_REGISTRATION` is enabled. A configured bootstrap administrator can view and disable accounts. Email-based password recovery and email verification need a mail provider and remain unimplemented. The local app is not yet approved for public hosting.

## 9. Acceptance criteria for the current project scope

The current project scope is considered represented when:

1. A researcher can find setup guidance, the expected dataset structure, and the research entry points in the repository.
2. With an authorized dataset and suitable dependencies, the documented training and evaluation workflows can be run and their metrics inspected.
3. With a compatible local checkpoint, the FastAPI app reports readiness, accepts supported images, and presents prediction probabilities and Grad-CAM explanations.
4. Without a checkpoint, the app clearly reports that prediction is unavailable.
5. The public documentation index links to all supplied thesis and manuscript files, and the repository communicates the research-only limitation.

## 10. Current limitations

The public repository does not contain the dataset or checkpoint, so a reader cannot run inference from the public files alone. The code and explanations do not establish clinical validity. No requirement is made here for hosted access, account management, or production-grade clinical privacy controls.

## 11. Full repository feature inventory

This section records the additional capabilities found by reviewing the project files. It distinguishes implemented capabilities from optional or conditional workflows.

| Area | Existing capabilities |
| --- | --- |
| Repository and setup | Root README, project banner, Python dependency files, Kaggle setup guide and notebook, Windows launcher, and documentation index. |
| Data discovery | Searches for a dataset root containing train, validation, or test folders; accepts split aliases including `val`, `valid`, and `validation`; scans class folders 0–4 and common raster image formats. |
| Data preprocessing | Reads grayscale images, can invert flagged images, clips intensities by percentiles, optionally applies CLAHE, resizes to 224 × 224, and caches preprocessed arrays. Training adds small affine, brightness, and contrast changes. |
| Task definitions | Five-class KL0–KL4, four-class with KL1 omitted, three-class KL2–KL4, and binary KL0–KL1 versus KL2–KL4 mappings are defined. |
| Model architectures | ResNet-50, DenseNet-121, EfficientNet-B3, ConvNeXt-Tiny, and Swin-T are available through `timm`. |
| Training objectives | Cross-entropy, class-weighted cross-entropy, Chen ordinal loss, CORAL, and soft-label loss are in the default experiment grid. CORN is also implemented as an optional trainable head/loss. |
| Experiment control | Single-run training accepts model, loss, task, seed, epochs, workers, image limit, pretrained-weight, and force options. The grid runner has two stages, resumes completed runs, chooses a stage-one loss using validation QWK and accuracy, and evaluates additional seeds for selected losses. |
| Evaluation | Stores training history, validation and test metrics, test predictions, and per-class probability columns. Metrics include accuracy, quadratic weighted kappa, mean absolute error, macro F1, precision, recall, MCC, one-off error share, per-class recall, majority baseline, and confusion matrix. |
| Statistical comparison | Provides percentile bootstrap intervals, paired bootstrap differences, and McNemar comparison. Aggregation creates CSV and Markdown tables, model selection information, confidence intervals, and confusion-matrix figures. |
| Dataset integrity | Counts images by split and grade, searches for near-identical validation/test images against training images, flags possible inverted images, writes reports and CSVs, and creates a review grid. |
| External evaluation | Evaluates a selected model on another labeled KL dataset and reports classification and ordinal metrics. It is an explicit workflow and does not establish broad clinical generalization. |
| Explainability | Generates Grad-CAM, Grad-CAM++, Score-CAM, and LIME maps; measures deletion and insertion AUC; compares maps; checks weight randomization; and summarizes results by prediction correctness and grade. |
| ROI analysis | Can sample test images for manual joint-space boxes and, when annotations are filled in, calculate overlap, pointing, and energy-in-ROI measures against random and center baselines. |
| Local inference interface | React/Vite serves the browser UI; FastAPI reports checkpoint presence, accepts one image per prediction request, and returns probabilities, predicted grade, inversion status, processed image, and Grad-CAM image. The browser can queue up to 10 JPG/PNG images. |
| Automated tests | pytest/HTTPX cover Python and API/database boundaries; Playwright/axe-core cover selected browser and accessibility behavior. Current run: 18 Python tests and 1 browser accessibility test passed. |
| Academic materials | Public index links to the supplied thesis versions, manuscript variants, and reviewer response. The names `v4 (1)` and `Manuscript_Blinded (1)` are byte-identical copies of their matching unsuffixed files. |

## 12. Additional functional requirements represented by the code

These requirements make the existing project inventory more complete. They describe current behavior rather than new feature commitments.

| ID | Requirement | Basis or status |
| --- | --- | --- |
| FR-08 | Dataset scanning shall recognize train, validation, and test split aliases and KL grade folders 0–4, while ignoring the configured `auto_test` directory. | Implemented in `data.py`. |
| FR-09 | Dataset preprocessing shall support grayscale conversion, inversion correction when a reviewed manifest is supplied, percentile clipping, optional CLAHE, resizing, and cache reuse. | Implemented in `data.py` and `integrity.py`. |
| FR-10 | Researchers shall be able to run one model configuration or a staged experiment grid with selected backbones, losses, seeds, and task mappings. | Implemented in `train.py` and `run_all.py`. |
| FR-11 | Model selection shall use validation metrics, and the training workflow shall record evaluation results and test predictions for review. | Implemented in `train.py`, which selects checkpoints using validation QWK then accuracy and evaluates the test split after selection. |
| FR-12 | Researchers shall be able to inspect per-class outcomes and ordinal grading errors, not only overall accuracy. | Implemented through the metrics and aggregate modules. |
| FR-13 | Researchers shall be able to compare runs statistically and export summary tables and confusion-matrix figures. | Implemented in `metrics.py` and `aggregate.py`. |
| FR-14 | Researchers shall be able to evaluate a selected model on a separate labeled KL dataset. | Implemented in `external.py`. |
| FR-15 | ROI localization metrics shall only be produced when reviewed ROI annotations are available. | Implemented as a conditional XAI workflow. |
| FR-16 | The local interface shall allow a user to change heatmap opacity, select result details, and print a report for completed predictions. | Historical static-page behavior; these controls have not yet been ported to the React interface. |

## 13. Requirements gaps and candidate additions

The items below are possible additions identified during analysis. They are not currently implemented requirements. Priority is a suggested order based on research reproducibility and reliability, and it should be confirmed in a later planning step.

### Recommended next additions

| Candidate ID | Candidate requirement | Why it may help |
| --- | --- | --- |
| C-01 | Extend backend checks to cover real checkpoint compatibility and inference behavior in an authorized model environment. | Route and permission behavior is tested with stub inference; no checkpoint is included in the repository. |
| C-02 | Enforce the 10-image queue limit on a server-side batch endpoint if the API changes from one image per request to batch submission. | Current requests contain one image each; the browser enforces the queue limit. |
| C-03 | Add a checkpoint compatibility check that verifies expected architecture, head type, class count, and model version before serving predictions. | `/api/status` currently checks whether a file exists, not whether it can be loaded by the configured model. |
| C-04 | Record a run manifest containing code revision, dependency versions, dataset fingerprint, preprocessing options, task mapping, model/loss, seed, and hardware. | Current metrics store CLI configuration, but a fuller manifest would make results easier to reproduce across environments and data revisions. |
| C-05 | Add API and end-to-end checks for app launch, upload, progress, partial failures, result display, and report printing. | Existing tests focus on research utilities and do not verify the complete user workflow. |
| C-06 | Document how dataset splits are created and verify patient- or study-level separation when identifiers are available. | The scanner consumes pre-existing splits. It cannot establish subject-level leakage prevention from folder labels alone. |

### Useful research additions

| Candidate ID | Candidate requirement | Why it may help |
| --- | --- | --- |
| C-07 | Add probability calibration and calibration metrics, with a calibration procedure fitted only on validation data. | The current output exposes probabilities, but the code does not provide a calibration workflow. |
| C-08 | Add uncertainty or out-of-distribution checks and a clear abstention state for low-quality or unfamiliar images. | The current app always reports a predicted grade when inference succeeds and has no uncertainty-based rejection. |
| C-09 | Expand external validation reports to include confidence intervals, subgroup results where metadata is authorized, and explicit domain-shift summaries. | The current external script reports core metrics for a separate labeled dataset, while broader validation remains a research goal. |
| C-10 | Add a maintained annotation protocol and inter-rater agreement workflow for ROI labels. | ROI analyses depend on manual boxes, and no annotation agreement workflow is currently present. |
| C-11 | Provide a report bundle with configuration, metrics, figures, limitations, and source-data provenance. | Aggregate outputs exist in multiple files, but the project does not currently generate a single reproducibility package. |

### Optional product and operations additions

| Candidate ID | Candidate requirement | Why it may help |
| --- | --- | --- |
| C-12 | Add CSV or JSON export of per-image inference summaries and a downloadable heatmap image. | The current interface provides a printable report but no structured inference export. |
| C-13 | Review the image-retention statement and upload limits when deployment or storage behavior changes. | Current docs describe temporary-file cleanup and the 20 MiB request limit; changes to persistence require an updated retention policy. |
| C-14 | Add a hosted deployment only after user access and data-governance review. | Local multi-account research workflow is implemented; the deployment remains loopback-only and unhosted. |
| C-15 | Add a Bengali interface or selectable language if intended users need it. | The current interface and technical documentation are in English; no language requirement has yet been confirmed. |
| C-16 | Provide PDF reading copies of the supplied Word documents and link both formats from the index if direct browser viewing is important. | The current repository preserves the original DOCX files, and browser preview support can vary. |
| C-17 | Audit the interface against an agreed accessibility target, including keyboard navigation, contrast, screen-reader announcements, and small-screen behavior. | The interface already includes several accessibility features, but no formal conformance audit is recorded. |

## 14. Requirements traceability by project area

| Project area | Primary files | Requirements covered |
| --- | --- | --- |
| Data discovery and preprocessing | `src/knee_oa_xai/data.py`, `src/knee_oa_xai/integrity.py` | FR-01, FR-03, FR-08, FR-09 |
| Configuration, models, and losses | `src/knee_oa_xai/config.py`, `models.py`, `losses.py` | FR-01, FR-02, FR-10 |
| Training and experiment grid | `src/knee_oa_xai/train.py`, `run_all.py` | FR-02, FR-10, FR-11 |
| Metrics and aggregation | `src/knee_oa_xai/metrics.py`, `aggregate.py` | FR-03, FR-12, FR-13 |
| External evaluation | `src/knee_oa_xai/external.py` | FR-14 |
| Explainability and ROI | `src/knee_oa_xai/xai.py`, `roi_tools.py` | FR-03, FR-15 |
| Local inference service and interface | `backend/server.py`, `backend/inference.py`, `frontend/src/App.tsx` | FR-04 through FR-06; FR-16 remains outstanding |
| Project and academic documentation | `README.md`, `kaggle/`, `documentation/`, `scripts/paper_extra_stats.py` | FR-07, QR-01, QR-05 |
| Test coverage | `tests/test_core.py` | Existing metric, data, mapping, and weighting checks |

## 15. Prioritization guidance

The current core is the research pipeline, reproducibility, accurate limitations, and authenticated local inference when an authorized checkpoint is available. Candidate additions C-01 through C-06 address the most direct gaps in reliability and experiment traceability. Calibration, uncertainty, expanded validation, and ROI annotation practice are research improvements. Hosted access, exports, email recovery, and localization depend on a confirmed product audience and data-handling requirements.

No candidate in Section 13 should be treated as approved scope until it is selected in the next planning step.

## 16. Overall project plan

This plan covers the research pipeline, local demonstration app, research reporting, and public repository as one project. It plans completion and verification of the current prototype. It does not plan a clinical product or assume that a hosted service is required.

### 16.1 Planning basis and assumptions

- The codebase, local inference interface, research scripts, academic files, and repository structure already exist. The plan is for integration, verification, and completion rather than a greenfield build.
- The data and compatible model checkpoint are not in the public repository. Their access, permissions, availability, and storage location must be confirmed before compute work starts.
- A full default experiment grid means 25 backbone/loss combinations at the first seed and up to 10 further runs for the selected loss per backbone at two additional seeds. A small pilot run should measure actual runtime before cloud use is estimated.
- The proposed schedule is 16 working weeks after scope and access approval. It assumes one research lead can coordinate part-time specialist support. Dataset access delays, ethics review, unavailable GPU quota, and journal review can extend the calendar.
- Role estimates are effort ranges, not assigned staff or payroll rates. One person may cover multiple roles.
- No paid cloud service, publication fee, dataset purchase, or hardware purchase is approved by this document.

### 16.2 Project goal and success measures

Deliver a reproducible research package for five-class KL grading that includes:

1. A documented, authorized dataset workflow with clear inclusion, exclusion, and split definitions.
2. A complete comparison of the planned model and loss grid, selected through validation data, with results reported using class-sensitive and ordinal metrics.
3. Statistical uncertainty and an independent-dataset evaluation when an appropriate labeled dataset is available.
4. Explainability and optional ROI analyses with the limits of those methods described.
5. A locally runnable demonstration interface when a compatible checkpoint is available.
6. A public repository with organized code and documents, a reproducibility guide, and clear research-only limitations.

Success is measured by completion of the milestone acceptance gates in Section 16.4, not by a target accuracy chosen in advance. Research findings and performance targets must be set from the approved study protocol and reported data.

### 16.3 Scope and planned feature releases

| Release | Scope | Included features | Excluded from this release |
| --- | --- | --- | --- |
| Research baseline | Establish the trustworthy experimental basis. | Dataset provenance and integrity checks, documented split level, preprocessing, default experiment grid, reproducible run configuration, metrics, confidence intervals, and comparisons. | Public raw images, unsupported claims of patient-level separation, and clinical decision use. |
| Research evaluation | Check performance and explanations. | Internal test evaluation, independent labeled-dataset evaluation where available, error analysis, XAI methods, ROI analysis when reviewed labels exist, and limitations. | General claims of broad hospital or population generalization without supporting data. |
| Local demo | Make a research checkpoint easier to inspect. | React interface, FastAPI service, image validation, checkpoint availability, probabilities, predicted KL grade, Grad-CAM view, status/errors, and PostgreSQL history. | Hosted multi-user service, patient record integration, diagnosis, or treatment advice. |
| Public research package | Make the project understandable and reproducible. | Setup guide, data-use and environment notes, method/result documentation, manuscript and thesis index, requirements traceability, and versioned release notes. | Redistribution of datasets, unapproved checkpoints, or unreviewed patient-level outputs. |

Calibration, uncertainty-based abstention, email recovery, structured exports, formal accessibility conformance, and hosted deployment remain candidate additions. Multi-user researcher accounts, account-scoped history, password changes, and bootstrap-admin account controls are implemented for local use. Public hosting still requires the deployment security and data-governance gates.

### 16.4 Deliverables and milestone gates

| Milestone | Required deliverable | Acceptance gate |
| --- | --- | --- |
| M0: Plan and governance | Approved research question, scope, data-access record, split protocol, roles, and compute plan. | Data owner and supervisor confirm that the intended use and data path are authorized. |
| M1: Data baseline | Dataset manifest, class/split counts, preprocessing record, integrity report, and reviewed split definition. | Missing or excluded images and near-duplicate/inversion findings are documented; split level and identifier limits are explicit. |
| M2: Reproducible baseline | Environment record, pilot timing, first-seed runs, and baseline metrics. | A second run using the recorded configuration reproduces the expected workflow and produces reviewable outputs. Numerical tolerance should be recorded after the pilot rather than invented before it. |
| M3: Experiment comparison | Complete default grid or a documented approved reduction, validation-based selection, seed runs, aggregate tables, confidence intervals, and confusion matrices. | Selection uses validation metrics; test data are not used to choose a model or tune hyperparameters. All skipped or failed runs are recorded. |
| M4: Generalization and explanation | External evaluation when eligible data exist, error analysis, XAI results, and ROI results only when reviewed boxes are available. | Dataset differences, uncertainty, label limits, and explanation limitations are reported with results. |
| M5: Local app verification | Checkpoint compatibility handling, server-side image validation, API checks, browser workflow review, and app instructions. | Missing checkpoint, invalid file, successful inference, and partial batch failure states are checked. No claim of clinical readiness is made. |
| M6: Research package | Final methods/results documentation, reporting checklist review, public repository index, version information, and release notes. | Claims match generated outputs, public files have approved distribution status, and remaining limitations are visible. |

### 16.5 Proposed timeline

The schedule is a planning estimate for 16 working weeks. Research dependencies and reviewer turnaround can extend it.

| Weeks | Workstream | Main work | Gate or output |
| --- | --- | --- | --- |
| 1–2 | Scope and governance | Confirm target question, data rights, protocol, dataset split level, compute access, collaborators, and reporting checklist. | M0 approved. |
| 3–4 | Data and baseline | Run integrity audit; verify label mapping and preprocessing; measure a pilot run; record environment and dataset fingerprint. | M1 and M2 baseline. |
| 5–8 | Training experiments | Run stage-one grid, inspect failures, select each backbone's loss on validation results, and run additional seeds. | M3 experiment results. |
| 9–10 | Statistics and generalization | Aggregate results, bootstrap intervals, paired model comparison, error analysis, and independent-dataset evaluation if data are available. | M4 evaluation tables and limitations. |
| 11–12 | Explainability and ROI | Run CAM/LIME studies, sanity checks, agreement and faithfulness measures; review ROI annotation protocol and run localization only if labels are approved. | M4 explanation package. |
| 13–14 | Local app and QA | Validate upload/error behavior, checkpoint compatibility, status flow, result presentation, and interface accessibility basics. | M5 app verification record. |
| 15–16 | Reporting and release | Reconcile manuscript claims with outputs, complete reporting checklist, update repository documents, archive approved artifacts, and tag a release. | M6 research package. |

Workstreams can overlap when they do not depend on an unfinished gate. Model training must not start against an unverified dataset or without approved data access. App work can proceed against a mock checkpoint-independent interface while an authorized checkpoint is unavailable.

### 16.6 Team roles and effort estimate

| Role | Main responsibility | Estimated effort |
| --- | --- | ---: |
| Project supervisor / sponsor | Approves scope and research protocol, reviews decisions, resolves resource constraints, and signs off on final claims. | 4–8 person-days |
| Research lead / project manager | Maintains requirements, schedule, decision log, experiment plan, manuscript alignment, and repository release. | 18–28 person-days |
| ML and data engineer | Owns dataset processing, model runs, metrics, experiment manifests, XAI workflows, and technical fixes. | 35–55 person-days |
| Data steward | Records dataset provenance, access rights, split identifiers, data handling, and approved output sharing. May be combined with research lead if qualified. | 5–10 person-days |
| Domain reviewer | Reviews KL grading context, inclusion/exclusion decisions, and ROI annotation guidance where available. This role does not imply clinical use of model predictions. | 4–10 person-days |
| App and QA engineer | Reviews React/FastAPI behavior, input validation, usability, accessibility, and automated integration coverage. | 10–18 person-days |
| Research editor / reproducibility reviewer | Checks manuscript methods and results against outputs and relevant reporting checklists. | 6–12 person-days |

Planning total is approximately 82–141 person-days if roles are filled separately. In a student project, roles can overlap, and supervisor/domain-review effort may be in-kind. The estimate excludes journal review and major new data collection.

### 16.7 Technology plan

| Layer | Planned technology | Project use |
| --- | --- | --- |
| Research language and environment | Python 3.11–3.13 recommended, virtual environment, pinned or recorded package versions | Reproducible scripts and notebooks. See the development setup guide for current compatibility notes. |
| Training | PyTorch, torchvision, timm, NumPy, pandas, scikit-learn, SciPy | Dataset pipeline, model training, evaluation, and statistical comparisons. |
| Image and explanation work | OpenCV, scikit-image, Matplotlib, pytorch-grad-cam, LIME | Preprocessing, integrity review, visual explanations, and figures. |
| Inference service | FastAPI, local Python process, `KOA_WEIGHTS` configuration | Local prediction endpoint and health/readiness endpoints. |
| User interface | Static HTML, CSS, and JavaScript | Local image selection, result review, explanations, and print output. |
| Experiment compute | Kaggle GPU as the no-cost first option where quota and availability permit; local GPU/CPU for suitable work; metered cloud GPU only as an approved fallback. | Training, XAI, and evaluation. |
| Versioning and public documentation | Git/GitHub, Markdown, Word files retained as supplied | Code history, issue tracking, documentation, and public academic material index. |

Keep large generated outputs, raw datasets, and checkpoints out of ordinary Git unless their distribution has been reviewed. Use an approved research storage location for working artifacts and record paths, hashes, access, and retention. GitHub's repository guidance recommends small repositories and suggests Git LFS for larger binary assets. Current manuscript files are below GitHub's 100 MiB per-file hard limit, but binary history still increases repository size.

### 16.8 Technology budget

The following is an estimate for planning only. It is not permission to purchase services. USD figures are used because the cited cloud price sheet is listed in USD. Local taxes, billing currency conversion, region, storage, networking, and machine fees can change the actual charge.

| Cost item | Baseline plan | Contingency / estimate |
| --- | --- | --- |
| GitHub public repository and documentation | USD 0 incremental software cost on GitHub Free for a personal account, assuming no paid add-ons are selected. | Review current account plan and any optional CI usage before adding paid services. |
| Kaggle GPU notebooks | USD 0 direct charge when available free quota is sufficient. | GPU availability and weekly quota are limited, so schedule and runtime cannot be guaranteed. |
| Paid GPU fallback | USD 0 committed in the baseline. | Capacity-planning example: 100–300 NVIDIA T4 GPU-hours at the listed USD 0.35 per GPU-hour is USD 35–105 for the GPU attachment alone. VM CPU/RAM, disk, network, regional price, and taxes are additional. Measure a pilot first and use the provider calculator for a real estimate. |
| Dataset hosting | USD 0 in the public repository plan. | Any approved private storage, transfer, or backup cost is unknown until dataset size, location, and policy are confirmed. |
| Software licenses | USD 0 assumed for listed open-source dependencies. | Check each dependency's license and any institutional license requirements before redistribution or deployment. |
| Personnel | Not priced. | Use the role effort estimate in Section 16.6 and the institution's approved rates if a cash budget is required. |
| Publication and dissemination | Not priced. | Journal fees, printing, travel, and conference charges depend on a selected venue and are outside the current technology estimate. |

**Baseline technology cash budget: USD 0**, assuming existing equipment and sufficient no-cost compute quota. **Paid compute contingency: USD 35–105 GPU-only** for the illustrative 100–300 hour range, plus unpriced VM and storage charges. A measured pilot and regional quote are required before setting a final not-to-exceed amount. No paid compute should be started until the project owner approves that amount.

### 16.9 Risk register and response

| Risk | Likelihood / impact | Response and owner |
| --- | --- | --- |
| Dataset access or redistribution permissions are incomplete. | Medium / High | Data steward records source, permitted use, retention, and sharing limits before analysis or release. |
| Patient/study identifiers are unavailable, so split-level leakage cannot be established. | Medium / High | Report the actual split level and identifier limitation. Do not claim patient-level independence without evidence. |
| GPU quota, queue, or session limits interrupt the experiment grid. | High / Medium | Pilot first, checkpoint runs, keep resumable outputs, schedule usage, and request paid fallback approval only if needed. |
| Long experiment duration produces incomplete comparisons. | Medium / High | Pre-register a staged grid, track run status, report deviations, and do not silently omit failed or unfinished configurations. |
| Results vary across seeds or datasets. | High / Medium | Report seed-level values, intervals, external performance, and domain-shift limitations. Avoid selecting a model based on the test set. |
| Grade labels or ROI boxes are inconsistent. | Medium / High | Document annotation guidance and reviewer process; report agreement or limitations if multiple raters are available. |
| XAI overlays are interpreted as clinical evidence. | Medium / High | Keep research-only notices adjacent to outputs and explain that heatmaps show model sensitivity rather than validated anatomy. |
| Checkpoint exists but is incompatible or corrupt. | Medium / Medium | Add a load/compatibility readiness check and test missing, invalid, and incompatible checkpoint states before release. |
| Upload inputs are malformed or unusually large. | Medium / Medium | Add server-side type, decode, size, and dimension validation before accepting app use beyond local demonstration. |
| Public repository accumulates large binary files or sensitive outputs. | Medium / High | Keep raw data and generated per-image outputs in approved storage; review every public artifact; consider release or LFS only when justified. |
| Manuscript names do not establish a trustworthy version order. | Medium / Medium | Preserve supplied filenames and record an owner-confirmed version map before asserting chronology. |

### 16.10 Research reporting and governance

Use the [CLAIM 2024 update](https://pmc.ncbi.nlm.nih.gov/articles/PMC11304031/) as a medical-imaging AI reporting checklist and [TRIPOD+AI](https://www.bmj.com/content/385/bmj-2023-078378) as a prediction-model reporting guide where applicable. These checklists are reporting aids. They do not certify study validity or clinical readiness.

Before a public release, record the dataset sources, sample counts, inclusion/exclusion rules, split level, preprocessing, model selection process, metrics and uncertainty, limitations, and availability of code/data/checkpoints. Review personal information and third-party rights in manuscripts and supplemental files. Keep claims tied to generated results and separate internal test evaluation from genuinely independent external evaluation.

### 16.11 Planning references

- [CLAIM 2024 update, Checklist for Artificial Intelligence in Medical Imaging](https://pmc.ncbi.nlm.nih.gov/articles/PMC11304031/) — reporting guidance for medical-imaging AI studies.
- [TRIPOD+AI statement, BMJ 2024](https://www.bmj.com/content/385/bmj-2023-078378) — reporting guidance for clinical prediction-model studies using AI methods.
- [Kaggle notebook documentation](https://www.kaggle.com/docs/notebooks) and [efficient GPU usage](https://www.kaggle.com/docs/efficient-gpu-usage) — hosted notebook setup, free accelerator availability, and quota constraints.
- [GitHub plans](https://docs.github.com/en/get-started/learning-about-github/githubs-plans) and [repository limits](https://docs.github.com/en/repositories/creating-and-managing-repositories/repository-limits) — public repository and repository size planning.
- [Google Cloud GPU pricing](https://cloud.google.com/products/compute/gpus-pricing) — reference for the illustrative T4 GPU-hour cost; full VM, disk, and network costs are additional.

Pricing and hosted compute availability were checked on 1 January 2027. Re-check the provider price sheet and account quota before making any spending decision.
