@echo off
title Jock Studio CN Patch - Restore English
cd /d "%~dp0"

python --version >nul 2>&1
if errorlevel 1 (
    echo [Error] Python not found. Please install Python 3.8+
    pause
    exit /b 1
)

python install.py --restore

echo.
pause
