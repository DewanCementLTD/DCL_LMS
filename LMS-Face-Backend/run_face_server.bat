@echo off
cd /d "%~dp0"

:: Activate the local venv (packages must be installed first — see README)
call "%~dp0.venv\Scripts\activate.bat"

uvicorn api:app --host 0.0.0.0 --port 8002 --reload
pause
