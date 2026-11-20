@echo off
title AI Cloud Resource Optimizer (Streamlit)
echo ============================================================
echo   Starting AI Cloud Resource Optimizer Platform (Streamlit)
echo   Local URL: http://localhost:8501
echo ============================================================
echo.
cd /d "%~dp0streamlit_app"
python -m streamlit run app.py
pause
