@echo off
title AI Cloud Resource Optimizer - Launcher
color 0E
echo ============================================================
echo   Starting AI Cloud Resource Optimizer (Both Services)
echo   1. Backend will start on:  http://localhost:8000
echo   2. Frontend will start on: http://localhost:5173
echo ============================================================
echo.

cd /d "%~dp0"

echo [1/2] Launching Backend Server in a new window...
start "AI Optimizer - Backend (8000)" cmd /k "start_backend.bat"

echo Waiting 3 seconds for backend to initialize...
timeout /t 3 /nobreak >nul

echo [2/2] Launching Frontend Server in a new window...
start "AI Optimizer - Frontend (5173)" cmd /k "start_frontend.bat"

echo.
echo ============================================================
echo   Both services are starting!
echo   Open your browser at: http://localhost:5173
echo ============================================================
echo.
timeout /t 5
