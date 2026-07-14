# -*- coding: utf-8 -*-
"""生成 .bat 文件，只用英文避免编码问题，中文由 Python 输出。"""

install_bat = """@echo off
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
"""

restore_bat = """@echo off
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
"""

with open("一键安装.bat", "w", encoding="ascii", newline="\r\n") as f:
    f.write(install_bat)
print("[+] 一键安装.bat generated")

with open("还原英文.bat", "w", encoding="ascii", newline="\r\n") as f:
    f.write(restore_bat)
print("[+] 还原英文.bat generated")
