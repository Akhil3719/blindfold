@echo off
setlocal enabledelayedexpansion

echo ========================================================
echo        Starting Blindfold Full-Stack Website
echo ========================================================
echo.

cd /d "%~dp0\backend"

:: Try system python
python -c "import fastapi, uvicorn" >nul 2>&1
if !errorlevel! equ 0 (
    echo [INFO] Using system Python...
    python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
    goto end
)

:: Try LibreOffice Python
if exist "C:\Program Files\LibreOffice\program\python.exe" (
    echo [INFO] Using installed Python 3.12 runtime...
    "C:\Program Files\LibreOffice\program\python.exe" -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
    goto end
)

echo [ERROR] Python with fastapi/uvicorn not found.
echo Please run: pip install fastapi uvicorn
pause

:end
