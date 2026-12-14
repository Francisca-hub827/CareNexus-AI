@echo off
cd /d "%~dp0"
py -3.11 --version || (echo Install Python 3.11 first. & pause & exit /b 1)
if not exist .venv\Scripts\python.exe py -3.11 -m venv .venv
if errorlevel 1 goto failed
.venv\Scripts\python.exe -m pip install --upgrade pip
if errorlevel 1 goto failed
.venv\Scripts\python.exe -m pip install -r requirements-local.txt
if errorlevel 1 goto failed
if not exist .env copy .env.example .env
 echo Setup finished. Open .env in VS Code and add your Groq API key.
 echo Then run INDEX_KNOWLEDGE.bat and START_FULL.bat.
pause
exit /b 0
:failed
 echo Installation failed. Read the error above and refer to START_HERE.md.
pause
exit /b 1
