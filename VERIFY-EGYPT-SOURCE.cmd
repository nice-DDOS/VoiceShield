@echo off
cd /d "%~dp0"
".venv\Scripts\python.exe" verify_synthetic_source.py
pause
