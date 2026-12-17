@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv312\Scripts\python.exe" (
  py -3.12 -m venv .venv312 || exit /b 1
)
".venv312\Scripts\python.exe" -c "import sys; assert sys.version_info[:2] == (3,12), sys.version" || exit /b 1
".venv312\Scripts\python.exe" -m pip install -r requirements.txt || exit /b 1
".venv312\Scripts\python.exe" -m unittest -v test_plant test_opcua_write || exit /b 1
echo Setup complete.
