@echo off
REM VPN Monitor - Single Check Script
REM This script should be placed in C:\vpn_monitor\run_check.bat
REM Use with Windows Task Scheduler for periodic checks (every 10 minutes)

cd /d C:\vpn_monitor

REM Run the VPN check
python vpn_check.py check > C:\vpn_monitor\vpn_check_last_run.log 2>&1

REM Exit silently (no pause)
exit /b 0
