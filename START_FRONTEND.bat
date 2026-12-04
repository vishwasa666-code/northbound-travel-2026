@echo off
setlocal
set "PATH=%ProgramFiles%\nodejs;%PATH%"
set "TPMS_BACKEND=http://127.0.0.1:8001"
cd /d "%~dp0frontend"
if not exist node_modules (
  echo Complete the one-time setup in README.md first.
  pause
  exit /b 1
)
call npm run dev
pause
