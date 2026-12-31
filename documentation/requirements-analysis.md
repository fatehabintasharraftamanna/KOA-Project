# Knee Osteoarthritis Grading Project Requirements Analysis

## 1. Purpose

This project is an academic research prototype for studying automated grading of knee osteoarthritis from knee X-ray images. Its research pipeline supports controlled comparisons of image-classification backbones and learning objectives for the ordered Kellgren–Lawrence (KL0–KL4) grades. It also provides model explanation workflows and an optional local interface for examining predictions.

The project is intended to make the research workflow easier to reproduce, inspect, and discuss. It is not intended to make clinical decisions.

## 2. Intended users

| User group | What they need from the project |
| --- | --- |
| Academic researchers and students | Prepare authorized datasets, train and evaluate models, compare experiments, and reproduce reported workflows. |
| Supervisors, reviewers, and research collaborators | Understand the project scope, inspect methods and outputs, and access the thesis and manuscript versions in the documentation index. |
| Developers demonstrating the local prototype | Run the Flask interface with a compatible, authorized model checkpoint and inspect predictions and Grad-CAM visualizations. |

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
- An optional local Flask application for image inference with a compatible checkpoint.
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
| FR-04 | The local application shall report whether a compatible checkpoint is available. | Implemented by the `/status` endpoint and interface. |
| FR-05 | When a compatible checkpoint is available, the local application shall accept up to 10 JPG or PNG images and return the five class probabilities, the predicted grade, the KL2-or-higher probability, and a Grad-CAM heatmap. | Implemented by the current interface and `/predict` endpoint. |
| FR-06 | The result interface shall let a user inspect per-image details and save a printable report. | Implemented in the current interface. |
| FR-07 | The repository shall provide an index linking to the supplied thesis, manuscript, and response-to-reviewers files while preserving their source filenames. | Implemented in `documentation/README.md`. |

## 6. Quality requirements

| ID | Requirement | Acceptance evidence |
| --- | --- | --- |
| QR-01 | Research runs shall expose their configuration and produce evaluation outputs that can be reviewed. | Run configuration and output files are documented by the research workflow. |
| QR-02 | The inference interface shall make model readiness, progress, errors, predicted grade, probabilities, and explanation views understandable. | Visible status messages, result table, probability display, and heatmap controls. |
| QR-03 | The local inference path shall not require a checkpoint to be committed to the repository. | The checkpoint is supplied locally through `KOA_WEIGHTS` or the documented local path. |
| QR-04 | Public repository contents shall exclude raw datasets, local environment files, and generated research outputs unless separately reviewed for sharing. | Repository ignore rules and documentation. |
| QR-05 | Research limitations and non-clinical use shall be communicated wherever the project or inference interface is described. | README and app disclaimer. |

## 7. Constraints and dependencies

- Source datasets are not included. Users need authorized access and must provide data in the documented layout.
- Model weights are not included. Local prediction requires a compatible checkpoint configured through `KOA_WEIGHTS` or the default application path.
- Training and full research workflows may require GPU-backed compute and the research dependencies.
- The optional inference interface runs through the local Flask application and uses the configured model checkpoint.
- X-ray files accepted by the current interface are JPG and PNG, with a maximum of 10 images per request batch.
- The repository has no declared software license. Public visibility does not grant reuse rights beyond any applicable permissions.

## 8. Assumptions and open questions

This analysis uses the current repository, application behavior, and documentation as its evidence. It does not include interviews or formal approval from external users.

- Dataset access, data-use permissions, and checkpoint provenance are handled by the researcher running the workflow.
- The supplied document filenames are preserved as given. Their names alone are not used to infer a complete submission chronology.
- Future decisions may be needed about PDF copies for browser viewing, supported deployment platforms, authentication, multilingual UI, and any additional user roles. These are not requirements of the current local research prototype.

## 9. Acceptance criteria for the current project scope

The current project scope is considered represented when:

1. A researcher can find setup guidance, the expected dataset structure, and the research entry points in the repository.
2. With an authorized dataset and suitable dependencies, the documented training and evaluation workflows can be run and their metrics inspected.
3. With a compatible local checkpoint, the Flask app reports readiness, accepts supported images, and presents prediction probabilities and Grad-CAM explanations.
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
| Local inference interface | Flask serves the static interface, reports checkpoint presence, accepts one image per prediction request, and returns probabilities, predicted grade, inversion status, processed image, and heatmap. The browser can queue up to 10 JPG/PNG images and shows details and a printable report. |
| Automated tests | Existing focused tests cover metric calculations, task mappings, basic image scanning and preprocessing, and class weighting. The repository does not currently show focused Flask API or browser interaction tests. |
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
| FR-16 | The local interface shall allow a user to change heatmap opacity, select result details, and print a report for completed predictions. | Implemented in `app/static/index.html`. |

## 13. Requirements gaps and candidate additions

The items below are possible additions identified during analysis. They are not currently implemented requirements. Priority is a suggested order based on research reproducibility and reliability, and it should be confirmed in a later planning step.

### Recommended next additions

| Candidate ID | Candidate requirement | Why it may help |
| --- | --- | --- |
| C-01 | Add automated tests for `/status`, valid and invalid `/predict` requests, missing or incompatible checkpoints, and cleanup of temporary upload files. | The current tests do not exercise the Flask API, while inference availability depends on external model files. |
| C-02 | Validate uploaded image content, file size, dimensions, and decode errors on the server, and return consistent per-file error details. | Browser checks are not a substitute for server-side validation. The server currently processes the submitted file and relies on OpenCV to reject unreadable images. |
| C-03 | Add a checkpoint compatibility check that verifies expected architecture, head type, class count, and model version before serving predictions. | `/status` currently checks whether a file exists, not whether it can be loaded by the configured model. |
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
| C-13 | Add an explicit image-retention statement and server-side upload limits to the local app documentation. | The server uses temporary files and removes them after each prediction, but the user-facing documentation could state this behavior and its limits more clearly. |
| C-14 | Add a hosted deployment, authentication, or multi-user workflow only if a future user group and data-governance plan require it. | The current application binds to localhost and has no account or hosted-service model. |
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
| Local inference service and interface | `app/server.py`, `app/inference.py`, `app/static/index.html` | FR-04 through FR-06, FR-16 |
| Project and academic documentation | `README.md`, `kaggle/`, `documentation/`, `scripts/paper_extra_stats.py` | FR-07, QR-01, QR-05 |
| Test coverage | `tests/test_core.py` | Existing metric, data, mapping, and weighting checks |

## 15. Prioritization guidance

The current core is the research pipeline, reproducibility, accurate limitations, and local inference when an authorized checkpoint is available. Candidate additions C-01 through C-06 address the most direct gaps in reliability and experiment traceability. Calibration, uncertainty, expanded validation, and ROI annotation practice are research improvements. Hosted access, authentication, exports, and localization depend on a confirmed product audience and data-handling requirements.

No candidate in Section 13 should be treated as approved scope until it is selected in the next planning step.
