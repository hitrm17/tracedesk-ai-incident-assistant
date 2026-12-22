@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  python -m venv .venv
  if errorlevel 1 goto problem
)
if not exist ".venv\ready" (
  .venv\Scripts\python.exe -m pip install -r requirements.txt
  if errorlevel 1 goto problem
  echo ok > .venv\ready
)
.venv\Scripts\python.exe app.py --open
if errorlevel 1 goto problem
exit /b 0
:problem
echo Use Python 3.11 or 3.12 and check your internet connection for first setup. docs\index.html also works offline.
pause
