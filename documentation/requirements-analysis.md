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
