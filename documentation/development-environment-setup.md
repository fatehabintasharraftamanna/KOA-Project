# Development Environment Setup

## Stack requirements

- Python 3.11–3.13 and a virtual environment for FastAPI, PyTorch, OpenCV, and the research workflow.
- Node.js LTS and npm for the React/TypeScript frontend.
- Docker Desktop (or Docker Engine with Compose) for local PostgreSQL.
- Git and access to the private `backend/` and `database/` repositories.

The public repository contains the research source, frontend, docs, and local deployment configuration. Clone the private backend/database repositories into the root as `backend/` and `database/`. Never commit `.env`, credentials, checkpoints, datasets, PostgreSQL files, or generated patient-level outputs.

## Install

```powershell
git clone https://github.com/fatehabintasharraftamanna/KOA_Project_team_fixed.git
cd KOA_Project_team_fixed
git clone https://github.com/fatehabintasharraftamanna/KOA_Project_team_fixed_backend.git backend
git clone https://github.com/fatehabintasharraftamanna/KOA_Project_team_fixed_database.git database
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements-app.txt
npm --prefix frontend install
Copy-Item .env.example .env
```

On macOS/Linux, replace `py -3.13` with `python3.13` and `.venv\Scripts\python.exe` with `.venv/bin/python`.

Edit `.env` and set a researcher username, a Werkzeug password hash, a long random `KOA_SESSION_SECRET`, and an authorized `KOA_WEIGHTS` path. Generate values locally:

```powershell
.\.venv\Scripts\python.exe -c "from getpass import getpass; from werkzeug.security import generate_password_hash; print(generate_password_hash(getpass('Local app password: ')))"
.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(48))"
```

The sample `DATABASE_URL` targets PostgreSQL in the root Compose setup. `KOA_COOKIE_SECURE=false` is for loopback HTTP development; enable secure cookies only behind approved HTTPS. The selected checkpoint is tracked with Git LFS; install Git LFS and run `git lfs pull` after cloning. Keep `.env` private and ignored by Git.

## Start the application

Start PostgreSQL and the API in terminal 1. Keep the API command running, then start Vite in terminal 2:

```powershell
docker compose up -d postgres
.\.venv\Scripts\python.exe -m uvicorn backend.server:app --reload --host 127.0.0.1 --port 8000
npm --prefix frontend run dev
```

Open `http://127.0.0.1:5173`. FastAPI's local OpenAPI page is `http://127.0.0.1:8000/docs`. `START_APP.bat` is the Windows convenience launcher. The initial Alembic migration is applied when the API starts. For a production build, run `npm --prefix frontend run build`; FastAPI serves `frontend/dist` when present.

`/api/status` checks checkpoint path availability. `/api/readyz` checks database access and loads the configured runtime once. The Docker deployment uses the ONNX artifact and lightweight ONNX Runtime; local `.pt` development uses PyTorch. After replacing the PyTorch checkpoint, regenerate the app artifact with `python scripts/export_checkpoint_onnx.py` (the `onnx` package is included in `requirements-dev.txt`).

## Tests and quality checks

Python backend/database checks use pytest with FastAPI's HTTPX test client. Frontend checks use Playwright and axe-core. Tests stub inference and do not require patient images or a model checkpoint. Install dev requirements and browser dependencies before running them:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
npm --prefix frontend install
npx --prefix frontend playwright install chromium
.\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider
npm --prefix frontend run build
npm --prefix frontend run test:e2e
```

The frontend test starts Vite and checks the sign-in view with axe-core. A separate browser/model flow against real inference still requires the configured service, checkpoint, and safe authorized image data.

## Keep private files out of Git

The root `.gitignore` excludes local environment files, model weights, dataset contents, results, PostgreSQL backups, build outputs, and dependency folders. The backend and database implementations are separate private Git repositories. Share no credentials, patient images, inference responses, or raw database files through public issues.
