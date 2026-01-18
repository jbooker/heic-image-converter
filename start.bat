@echo off
echo Starting HEIC to JPG Converter...
echo.

cd /d "%~dp0"

REM Activate virtual environment and start Flask app
.venv\Scripts\python.exe app.py

pause
