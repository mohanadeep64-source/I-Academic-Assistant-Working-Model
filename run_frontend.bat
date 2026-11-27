@echo off
title Streamlit Frontend Application
cd /d "%~dp0"
echo Starting Streamlit Frontend on http://localhost:8501 ...
.\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8501
pause
