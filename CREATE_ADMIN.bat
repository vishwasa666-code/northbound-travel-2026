@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Run START_NORTHBOUND.bat once before creating an admin account.
  pause
  exit /b 1
)
.venv\Scripts\python.exe manage.py createsuperuser
pause
