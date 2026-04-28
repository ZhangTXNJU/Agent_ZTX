@echo off
chcp 65001 >nul
set PYTHONIOENCODING=utf-8
set PYTHONUTF8=1

echo Starting AI Agent Web Server...
echo.

cd /d "%~dp0"
venv\Scripts\python.exe src\web\app.py

pause
