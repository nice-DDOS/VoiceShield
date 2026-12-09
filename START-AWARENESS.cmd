@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
 echo Run SETUP-AWARENESS.cmd first.
 pause
 exit /b 1
)
start "" "http://127.0.0.1:8003/prepare"
".venv\Scripts\python.exe" -m uvicorn awareness_server:app --host 127.0.0.1 --port 8003
pause
