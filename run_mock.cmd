@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv312\Scripts\python.exe" (
  call setup.cmd || exit /b 1
)
set "TWIN_MODE=mock"
".venv312\Scripts\python.exe" -m uvicorn main:app --host 127.0.0.1 --port 8000
