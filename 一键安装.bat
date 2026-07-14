@echo off
title Jock Studio CN Patch Installer
cd /d "%~dp0"

python --version >nul 2>&1
if errorlevel 1 (
    echo [Error] Python not found. Please install Python 3.8+
    echo Download: https://www.python.org/downloads/
    echo Check "Add Python to PATH" during installation.
    echo.
    pause
    exit /b 1
)

python install.py %*

if errorlevel 1 (
    echo.
    echo [Error] Installation failed.
    pause
    exit /b 1
)

echo.
pause
