@echo off
cd /d "%~dp0"
set PREVIEW_MODE=
set EMBEDDING_PROVIDER=
.venv\Scripts\python.exe -m app.rag.ingest
if errorlevel 1 echo Indexing failed. Check configuration and internet connection.
pause
