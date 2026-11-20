@echo off
title AI Cloud Resource Optimizer - Frontend
color 0B
echo ============================================================
echo   Starting AI Cloud Resource Optimizer Frontend (Vite)...
echo   URL: http://localhost:5173
echo ============================================================
echo.

cd /d "%~dp0\frontend"
npm run dev
if errorlevel 1 (
    echo.
    echo Frontend encountered an error or was stopped.
)
pause
