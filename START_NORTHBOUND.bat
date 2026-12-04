@echo off
setlocal
set "PATH=%ProgramFiles%\nodejs;%PATH%"
set "TPMS_BACKEND=http://127.0.0.1:8001"
cd /d "%~dp0"
title Northbound Travel - Setup and launch

where npm >nul 2>&1
if errorlevel 1 (
  echo Install Node.js 20 or 22 LTS, then open this file again.
  goto failed
)

if not exist ".venv\Scripts\python.exe" (
  where py >nul 2>&1
  if errorlevel 1 (
    python -m venv .venv
  ) else (
    py -3.12 -m venv .venv || py -3.11 -m venv .venv
  )
  if errorlevel 1 (
    echo Install Python 3.11 or 3.12 and open this file again.
    goto failed
  )
)

set "PYTHON_EXE=.venv\Scripts\python.exe"
"%PYTHON_EXE%" -c "import socket; a=socket.socket(); b=socket.socket(); a.bind(('127.0.0.1',8001)); b.bind(('127.0.0.1',5174))" >nul 2>&1
if errorlevel 1 (
  echo Port 8001 or 5174 is already in use. Close older TPMS or Vite windows, then retry.
  goto failed
)

"%PYTHON_EXE%" -m pip install --disable-pip-version-check -r requirements.txt || goto failed
"%PYTHON_EXE%" manage.py migrate || goto failed
"%PYTHON_EXE%" manage.py seed_demo || goto failed
"%PYTHON_EXE%" manage.py setup_roles || goto failed

pushd frontend
if not exist "node_modules\.bin\vite.cmd" (
  call npm ci
  if errorlevel 1 (
    popd
    goto failed
  )
)
popd

start "Northbound Travel - Django" cmd /k "%PYTHON_EXE% manage.py runserver 127.0.0.1:8001 --noreload"
powershell -NoProfile -Command "for ($i=0; $i -lt 30; $i++) { try { $r=Invoke-WebRequest -UseBasicParsing http://127.0.0.1:8001/api/session/ -TimeoutSec 3; if ($r.StatusCode -eq 200) { exit 0 } } catch { Start-Sleep -Seconds 1 } }; exit 1"
if errorlevel 1 (
  echo Django did not start. Check the Django window for details.
  goto failed
)
pushd frontend
echo Website: http://127.0.0.1:5174/
echo Admin:   http://127.0.0.1:8001/admin/
call npm run dev -- --host 127.0.0.1 --port 5174 --strictPort --force --open
if errorlevel 1 (
  popd
  goto failed
)
popd
exit /b 0

:failed
echo.
echo Northbound Travel could not start. See the message above.
pause
exit /b 1
