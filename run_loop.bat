@echo off
REM VPN Monitor - Windows Startup Script
REM This script should be placed in C:\vpn_monitor\run_loop.bat

cd /d C:\vpn_monitor

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python from https://www.python.org/downloads/
    pause
    exit /b 1
)

REM Check if requests is installed
python -c "import requests" >nul 2>&1
if %errorlevel% neq 0 (
    echo Installing required package: requests
    pip install requests
)

REM Run the VPN monitor loop
echo.
echo Starting VPN Monitor Loop...
echo.
python vpn_check.py loop

REM If script exits, keep window open for debugging
pause
