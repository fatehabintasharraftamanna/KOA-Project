<p align="center">
  <img src="assets/project-banner.svg" alt="Knee Osteoarthritis Grading: explainable deep learning research project" width="100%">
</p>

<p align="center">
  <strong>Research code and reproducible experiment outputs for five-class knee osteoarthritis grading from X-ray images.</strong><br>
  CNN and Transformer comparison · Ordinal-learning objectives · Explainable AI
</p>

> **Academic research prototype only.** This project is not a medical device. Its output is not a diagnosis and must not be used to guide treatment or clinical decisions.

## Project overview

This project contains Python code for experimenting with five-class Kellgren–Lawrence (KL0–KL4) grading of knee radiographs. It includes a PyTorch training and evaluation pipeline, explainable-AI utilities, and an optional Flask application for local inference.

The source dataset, trained model weights, image-level outputs, and generated research results are not included in this public snapshot. The thesis and manuscript files supplied for public access are indexed in the [academic documentation](documentation/README.md). Dataset setup notes are in the [Kaggle guide](kaggle/KAGGLE_STEPS.md).

## Project capabilities

- Train and evaluate CNN and Transformer image-classification backbones for ordered KL grades.
- Use standard and ordinal-learning losses implemented in the research code.
- Run dataset integrity checks and model evaluation workflows.
- Generate saliency explanations and optional ROI-localization analyses.
- Run an optional local Flask inference interface when an authorized compatible checkpoint is supplied.

## Technologies

- **Python 3.10+**, **PyTorch**, **torchvision**, and **timm**
- **NumPy**, **pandas**, **SciPy**, **scikit-learn**, **scikit-image**, **OpenCV**, and **Matplotlib**
- **pytorch-grad-cam** and **LIME**
- **Flask** for the local inference API and a static **HTML/CSS/JavaScript** interface

Dependency lists are maintained in [`requirements.txt`](requirements.txt), [`requirements-research.txt`](requirements-research.txt), and [`requirements-app.txt`](requirements-app.txt). There is no Node.js package configuration.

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

## Repository structure

```text
.
├── .vscode/                 VS Code launch profiles
├── app/                     Flask server, inference adapter, static UI
├── assets/                  Original README project banner
├── datasets/                Local dataset location; source images are not included
├── documentation/           Project planning, architecture, thesis, and manuscript files
│   ├── thesis/
│   ├── research-papers/
│   ├── course-syllabus/
│   ├── references/
│   └── supplementary-materials/
├── kaggle/                  GPU notebook and training instructions
├── scripts/                 Additional paper statistics
├── src/knee_oa_xai/         Research, training, evaluation, and XAI code
├── tests/                   Existing focused automated tests
├── requirements.txt         Full research dependencies
├── requirements-research.txt Research dependency subset
├── requirements-app.txt     Demo application dependencies
└── START_APP.bat            Windows demo launcher
```

The dataset is not stored in this repository. Expected layout:

```text
<dataset>/
├── train/{0,1,2,3,4}/
├── val/{0,1,2,3,4}/
└── test/{0,1,2,3,4}/
```

## Installation and execution

Use Python 3.10 or later. From the repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

On macOS/Linux, activate with `source .venv/bin/activate`. To use the app, install `requirements-app.txt`; the Windows launcher does this automatically. The research dependency subset is listed in `requirements-research.txt`.

The public snapshot does not contain a model checkpoint. Obtain a compatible checkpoint only from an authorized source and configure it locally using `KOA_WEIGHTS` (see below).

### Run the Flask demo

On Windows, run `START_APP.bat`. Otherwise, from the repository root:

```text
python -m pip install -r requirements-app.txt
python app/server.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000). Upload a supported knee X-ray to view the five KL probabilities, the KL2-or-higher probability, and a Grad-CAM overlay. The app also accepts the optional `KOA_WEIGHTS` environment variable for a compatible checkpoint path.

The default checkpoint path is `app/weights/best.pt`, which is intentionally excluded from Git. Set `KOA_WEIGHTS` to an authorized compatible checkpoint:

```powershell
$env:KOA_WEIGHTS = "C:\path\to\authorized\best.pt"
python app/server.py
```

On macOS/Linux:

```text
KOA_WEIGHTS=/path/to/authorized/best.pt python app/server.py
```

Without a checkpoint, the application page can load, but prediction requests are unavailable.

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

- No dataset, trained checkpoint, or research output files are distributed in this snapshot.
- Performance on independent hospitals, scanners, and populations has not been established by this software release.
- XAI maps are model explanations, not clinical evidence or validated anatomical findings. ROI localization requires reviewed annotations.
- Reproducing research workflows requires authorized dataset access and suitable compute.

Future work could include independent multi-site validation, calibration and subgroup analysis, stronger data-shift evaluation, and carefully reviewed ROI studies. These are directions for further research, not completed findings.

## Academic Documentation

See the [project documentation index](documentation/README.md) for the supplied thesis, manuscript, and reviewer-response files, plus links to planning documents. The [requirements analysis and project plan](documentation/requirements-analysis.md) records the project purpose, scope, features, schedule, team roles, risks, and technology budget. The [system architecture design](documentation/system-architecture.md) explains the frontend, backend, storage, API, and research pipeline.

## Academic and medical-use disclaimer

This repository is for research and educational use. It is not a medical device, has not been established here as clinically validated, and must not be used for diagnosis, treatment, triage, or other patient-care decisions. Consult qualified healthcare professionals for medical concerns.

## Project credits and contributions

Individual contributor and supervisor names are omitted pending publication consent. No publication status or individual contribution breakdown is asserted by this README.

Issues and pull requests may be used for corrections or improvements. Please include the affected workflow, validation performed, and any impact on research methodology or reported results.

## License

No license is currently specified for this repository. Public availability should not be taken as permission to reuse or redistribute its code, documents, or model weights; confirm applicable rights with the project owners.
