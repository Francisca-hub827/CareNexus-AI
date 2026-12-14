@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
 echo Create a Python 3.11 virtual environment first. See START_HERE.md.
 pause
 exit /b 1
)
set PREVIEW_MODE=
set EMBEDDING_PROVIDER=
.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
pause
