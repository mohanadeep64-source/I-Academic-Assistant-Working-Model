@echo off
title AI Academic Assistant - Servers
echo ========================================================
echo  Starting AI Academic Assistant Servers
echo ========================================================
echo.

echo 1. Launching FastAPI Backend on http://127.0.0.1:8000 ...
start "FastAPI Backend" cmd /k "title FastAPI Backend && cd /d "%~dp0" && .\.venv\Scripts\python.exe -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000"

timeout /t 2 /nobreak >nul

echo 2. Launching Streamlit Frontend on http://localhost:8501 ...
start "Streamlit Frontend" cmd /k "title Streamlit Frontend && cd /d "%~dp0" && .\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8501"

echo.
echo Both servers have been launched in separate console windows!
echo - Backend Swagger docs: http://127.0.0.1:8000/docs
echo - Frontend Application: http://localhost:8501
echo ========================================================
pause
