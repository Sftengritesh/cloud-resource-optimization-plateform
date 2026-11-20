@echo off
title AI Cloud Resource Optimizer - Backend
color 0A
echo ============================================================
echo   Starting AI Cloud Resource Optimizer Backend (FastAPI)...
echo   URL:  http://localhost:8000
echo   Docs: http://localhost:8000/docs
echo ============================================================
echo.

cd /d "%~dp0"
python run_backend.py
if errorlevel 1 (
    echo.
    echo Backend encountered an error or was stopped.
)
pause
