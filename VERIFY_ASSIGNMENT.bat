@echo off
setlocal
set "PATH=%ProgramFiles%\nodejs;%PATH%"
set "TPMS_BACKEND=http://127.0.0.1:8001"
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (echo Run START_NORTHBOUND.bat first. & pause & exit /b 1)
set "PY=.venv\Scripts\python.exe"
%PY% manage.py check || goto failed
%PY% manage.py makemigrations --check --dry-run || goto failed
%PY% manage.py migrate || goto failed
%PY% manage.py test core || goto failed
pushd frontend
call npm run build
if errorlevel 1 (popd & goto failed)
popd
echo Automated checks passed. Complete manual acceptance checks in ENTERPRISE_CHECKLIST.md.
pause
exit /b 0
:failed
echo Verification failed. Review the output above.
pause
exit /b 1
