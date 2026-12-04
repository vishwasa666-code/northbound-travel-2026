@echo off
setlocal
set "PATH=%ProgramFiles%\nodejs;%PATH%"
set "TPMS_BACKEND=http://127.0.0.1:8001"
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
  echo Complete the one-time setup in README.md first.
  pause
  exit /b 1
)
.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8001 --noreload
pause
