# Development Environment Setup

## 1. What is included

This repository uses Git/GitHub for version control, VS Code for editing/debugging, Python virtual environments for dependency isolation, and local environment variables for optional checkpoint configuration.

| Area | Project setup |
| --- | --- |
| Source control | Public GitHub repository; work from `main` or a feature branch and review `git status` before committing. |
| IDE | VS Code workspace settings, Python/Pylance extension recommendations, a local Flask launch profile, and a pytest debug profile. |
| Runtime | Python 3.11–3.13 is the recommended project range. The current test run used Python 3.13.5. App packages installed, but PyTorch's native Windows import currently fails because `libomp140.x86_64.dll` is missing; real inference is blocked until resolved. |
| Virtual environment | `.venv` at repository root; excluded from Git. |
| Application dependencies | `requirements-app.txt` for the local inference UI and service. |
| Research dependencies | `requirements-research.txt` for training, evaluation, explainability, and statistical workflows. |
| Full development dependencies | `requirements-dev.txt` includes the full project dependency set and pytest. |
| Local config | Copy `.env.example` to `.env`; the app loads it with `python-dotenv`. `.env`, checkpoint/data files, and the SQLite history file are ignored by Git. |
| Dataset, results, and database files | Dataset root is passed to research commands with `--data`; outputs go to local `results/`. Local database files, journals, and backups are also ignored. None belongs in ordinary Git commits. |

Python 3.10 reached end-of-life on 2026-10-01. PyTorch’s current Windows installation page lists Python 3.10–3.14 support, but this project recommends 3.11–3.13 for a conservative development range and asks contributors to verify dependency wheels before using 3.14. Python test success alone does not prove PyTorch/model compatibility. [Python 3.10 release status](https://www.python.org/downloads/release/python-31022/) · [PyTorch local install guidance](https://pytorch.org/get-started/locally/).

## 2. Clone from GitHub and open VS Code

Install Git, Python, and VS Code from their official sources. Then, in a terminal:

```powershell
git clone https://github.com/fatehabintasharraftamanna/KOA_Project_team_fixed.git
cd KOA_Project_team_fixed
code .
```

In VS Code, install the recommended Microsoft Python and Pylance extensions if prompted. Choose **Python: Select Interpreter** and select the repository’s `.venv`. The workspace defaults configure pytest discovery under `tests`, use `.env`, and hide Python cache files from Explorer.

## 3. Create the virtual environment

### Windows PowerShell

Use the Python launcher to select Python 3.13:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
```

For only the local demo, install `requirements-app.txt` instead of `requirements-dev.txt`. The full development set includes research libraries and can take longer, especially PyTorch.

### macOS/Linux

```bash
python3.13 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements-dev.txt
```

Use `requirements-app.txt` instead for the local UI only. These commands avoid changing global Python packages; activation is optional.

### PyTorch and compute

The dependency files include `torch` and `torchvision`. If a local GPU/CUDA build is needed, select the exact OS, package manager, Python, and compute platform in the [official PyTorch install selector](https://pytorch.org/get-started/locally/) before installing; do not guess a CUDA wheel. The local Flask inference adapter runs on CPU. The documented training workflow is intended for a suitable GPU environment such as Kaggle.

## 4. Configure local sign-in and the model checkpoint

Copy the template to a local `.env` file:

```powershell
Copy-Item .env.example .env
```

Create a password hash and a random Flask session secret locally. These commands prompt for the password without printing it, then print values to copy into `.env`:

```powershell
.\.venv\Scripts\python.exe -c "from getpass import getpass; from werkzeug.security import generate_password_hash; print(generate_password_hash(getpass('Local app password: ')))"
.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(48))"
```

Set `KOA_APP_USERNAME`, `KOA_APP_PASSWORD_HASH`, and `KOA_SESSION_SECRET` in `.env`. Keep the generated values private. Leave `KOA_COOKIE_SECURE=false` for local HTTP. Set it to `true` only behind an approved HTTPS reverse proxy. The account is a single local researcher account; the project does not provide public registration, a user database, or remote identity management.

Edit `KOA_WEIGHTS` in `.env` to point to an authorized compatible checkpoint. The template uses `app/weights/best.pt`; use a Windows absolute path with forward slashes if the checkpoint is elsewhere:

```dotenv
KOA_WEIGHTS=C:/models/authorized/koa-best.pt
```

The `app/weights/best.pt` file is ignored by Git. The public repository does not distribute model weights. Never add `.env`, raw X-ray data, checkpoints, or patient-level outputs to a commit. The local `.env` is loaded by the inference module and VS Code launch profiles. The login screen reports if sign-in is not configured; `/status` and `/predict` remain unavailable until a password hash and session secret are set.

## 5. Run and debug the local app

From the repository root:

```powershell
.\.venv\Scripts\python.exe backend\server.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000) and sign in with the local account. If no compatible checkpoint exists, the page displays a model-not-ready message; predictions remain unavailable. In VS Code, use **Run local Flask analyzer** from Run and Debug. Stop the server with `Ctrl+C` in the terminal.

On macOS/Linux:

```bash
.venv/bin/python backend/server.py
```

`START_APP.bat` is the Windows convenience launcher. It creates `.venv` when missing, installs app requirements, opens the local URL, and starts the Flask process.

## 6. Run the project tests

The public repository contains research-core and static UI checks. Flask/API and SQLite tests are in the private `backend/` and `database/` repositories; clone those repositories into the project root if you have access. The full suite does not use the real checkpoint and stubs inference in route tests.

With both private repositories cloned, run the complete suite:

```powershell
.\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider
```

If you only have the public repository, run the available public tests:

```powershell
.\.venv\Scripts\python.exe -m pytest -q tests
```

On macOS/Linux, replace `.\.venv\Scripts\python.exe` with `.venv/bin/python`.

VS Code also provides **Run project tests**. The latest workspace run completed **26 tests** with pytest. See the [Testing and QA report](testing-and-qa.md) for test categories and limits. Static UI tests do not replace browser testing; stubbed API tests do not validate the real model.

## 7. Run research workflows

Research scripts require authorized data in the expected class/split layout. Keep the dataset outside public Git and pass its actual local path explicitly:

```powershell
.\.venv\Scripts\python.exe src\knee_oa_xai\integrity.py --data "D:\authorized\koa-data" --out results
.\.venv\Scripts\python.exe src\knee_oa_xai\run_all.py --data "D:\authorized\koa-data" --out results --stage 1
```

The source dataset is not provided in the public repository. Consult the [dataset note](../datasets/README.md) and [Kaggle setup guide](../kaggle/KAGGLE_STEPS.md) before preparing or sharing data.

## 8. GitHub workflow

```powershell
git status --short --branch
git pull --ff-only origin main
git switch -c docs/my-change
# edit and review files
git diff --check
git status --short
git add README.md documentation/my-change.md
git commit -m "Describe the change"
git push -u origin docs/my-change
```

Use a branch for a focused change and open a pull request when review is needed. If working directly on `main` is already the team convention, pull first and review the exact staged diff before committing. Do not stage `.env`, `.venv`, datasets, weights, or generated `results/`.

## 9. Repository structure map

```text
.
├── .vscode/                  Workspace settings, launch profiles, extension suggestions
├── app/                      Flask server, SQLite query layer, inference adapter, static UI
├── datasets/                 Local dataset location (contents ignored)
├── documentation/            Requirements, plans, architecture, UI/UX, and handoff docs
├── kaggle/                   GPU notebook and research setup guide
├── src/knee_oa_xai/          Research, training, evaluation, and XAI modules
├── tests/                    Existing Python tests
├── .env.example              Safe template for local checkpoint path
├── requirements-app.txt      App runtime dependencies
├── requirements-research.txt Research workflow dependencies
├── requirements-dev.txt      Full project set plus pytest
└── START_APP.bat             Windows app launcher
```

## 10. Troubleshooting

| Symptom | Check |
| --- | --- |
| `py -3.13` cannot find an interpreter | Install a 64-bit supported Python release and confirm with `py --list`; choose a version compatible with the dependency wheels. |
| VS Code imports differ from the terminal | Re-select the workspace `.venv` interpreter, then create a new terminal. |
| `ModuleNotFoundError` after clone | Install the relevant requirements file using `.venv`’s Python, not system `pip`. |
| App reports missing weights | Check `.env` spelling and checkpoint path; `/status` only reports file availability and a readable compatible checkpoint is still required. |
| Checkpoint exists but inference fails | Confirm architecture/class/head compatibility and dependency versions. The current app’s readiness check does not fully validate checkpoint compatibility. |
| Port 5000 is already in use | Stop the other local process or update the server configuration through a reviewed code change; this project does not currently expose a port environment variable. |
| Git wants to add a large or private file | Inspect `git status` and `.gitignore`; remove it from staging and keep it in approved local/research storage. |

## 11. References

- [Python downloads and release status](https://www.python.org/downloads/)
- [Python `venv` documentation](https://docs.python.org/3/library/venv.html)
- [PyTorch installation selector](https://pytorch.org/get-started/locally/)
- [VS Code Python environments](https://code.visualstudio.com/docs/python/environments)
- [VS Code Python settings](https://code.visualstudio.com/docs/python/settings-reference)
- [GitHub: Cloning a repository](https://docs.github.com/en/repositories/creating-and-managing-repositories/cloning-a-repository)
