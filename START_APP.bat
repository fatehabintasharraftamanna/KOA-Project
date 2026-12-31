@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe python -m venv .venv
call .venv\Scripts\activate
python -m pip install -r requirements-app.txt
start "" http://127.0.0.1:5000
python backend\server.py
pause
