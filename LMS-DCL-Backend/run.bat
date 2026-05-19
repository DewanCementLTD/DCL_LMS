@echo off
echo Starting LMS DCL Backend on port 8003...
cd /d "%~dp0"

:: Try local venv first, fall back to LMS-Backend venv
if exist ".venv\Scripts\activate.bat" (
    call .venv\Scripts\activate.bat
) else if exist "..\LMS-Backend\.venv\Scripts\activate.bat" (
    call ..\LMS-Backend\.venv\Scripts\activate.bat
) else if exist "C:\Erp_Systems\HRMS_LMS_APP\GIT_NEW\LMS-Backend\.venv\Scripts\activate.bat" (
    call C:\Erp_Systems\HRMS_LMS_APP\GIT_NEW\LMS-Backend\.venv\Scripts\activate.bat
)

uvicorn main:app --host 0.0.0.0 --port 8003 --reload
pause
