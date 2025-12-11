@echo off
echo.
echo ====================================================
echo       MORA Web Interface - Starting...
echo ====================================================
echo.

cd /d "%~dp0"

REM Activate virtual environment
if exist "venv\Scripts\activate.bat" (
    call venv\Scripts\activate.bat
) else (
    echo [!] Virtual environment not found. Creating...
    python -m venv venv
    call venv\Scripts\activate.bat
    pip install -r requirements.txt
)

REM Install Flask if not present
pip show flask >nul 2>&1
if errorlevel 1 (
    echo [*] Installing Flask...
    pip install flask flask-cors
)

echo.
echo [*] Starting MORA Web Server...
echo [*] Access: http://localhost:5000
echo.

cd frontend
python app.py

pause
