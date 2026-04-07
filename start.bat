@echo off
echo Starting Zambeze Account Creator...
echo.

REM Navigate to script directory
cd /d "%~dp0"

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Run Flask app
python app.py

pause
