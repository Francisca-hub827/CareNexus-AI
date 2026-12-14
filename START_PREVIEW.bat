@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
 echo First create a Python 3.11 virtual environment and install requirements-preview.txt as described in START_HERE.md.
 pause
 exit /b 1
)
set PREVIEW_MODE=true
set EMBEDDING_PROVIDER=offline
set GROQ_API_KEY=
set OPENAI_API_KEY=
.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
pause
