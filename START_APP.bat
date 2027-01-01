@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe python -m venv .venv
call .venv\Scripts\activate
if not exist .env copy .env.example .env
python -m pip install -r requirements-app.txt
docker compose up -d postgres
if errorlevel 1 (
  echo Could not start PostgreSQL. Install Docker Desktop and try again.
  pause
  exit /b 1
)
call npm --prefix frontend install
start "Knee OA Frontend" cmd /k "cd /d %CD%\frontend && npm run dev"
start "" http://127.0.0.1:5173
python -m uvicorn backend.server:app --host 127.0.0.1 --port 8000
pause
