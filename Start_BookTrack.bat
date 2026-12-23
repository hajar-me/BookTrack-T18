@echo off
setlocal
cd /d "%~dp0backend"
if not exist ".venv\Scripts\python.exe" (
  python -m venv .venv || goto failed
)
set "PY=.venv\Scripts\python.exe"
"%PY%" -m pip install -r requirements.txt || goto failed
"%PY%" setup_local.py || goto failed
"%PY%" prepare_demo.py || goto failed
start "BookTrack API" ".venv\Scripts\python.exe" app.py
start "BookTrack Website" ".venv\Scripts\python.exe" -m http.server 5500 --bind 127.0.0.1 --directory "..\frontend"
timeout /t 3 /nobreak >nul
start "" "http://127.0.0.1:5500/index.html"
exit /b 0
:failed
echo Setup stopped. Check the message above and START_HERE.md.
pause
exit /b 1
