# VPN Monitor - Windows PowerShell Setup Assistant
# Run as Administrator: powershell -ExecutionPolicy Bypass -File setup.ps1

$ErrorActionPreference = "Stop"

Write-Host "========================================" -ForegroundColor Green
Write-Host "  VPN Monitor - Windows Setup Assistant" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""

# Check if running as Administrator
if (-NOT ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    Write-Host "ERROR: This script must be run as Administrator!" -ForegroundColor Red
    Write-Host "Right-click PowerShell and select 'Run as administrator'" -ForegroundColor Yellow
    exit 1
}

# Step 1: Check Python installation
Write-Host "[1/5] Checking Python installation..." -ForegroundColor Cyan
$pythonVersion = python --version 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Python is not installed or not in PATH" -ForegroundColor Red
    Write-Host "Download from: https://www.python.org/downloads/" -ForegroundColor Yellow
    exit 1
}
Write-Host "✓ Python found: $pythonVersion" -ForegroundColor Green

# Step 2: Install requests package
Write-Host "[2/5] Checking requests package..." -ForegroundColor Cyan
python -c "import requests" 2>&1 | Out-Null
if ($LASTEXITCODE -ne 0) {
    Write-Host "Installing requests package..." -ForegroundColor Yellow
    pip install requests
    if ($LASTEXITCODE -ne 0) {
        Write-Host "ERROR: Failed to install requests" -ForegroundColor Red
        exit 1
    }
}
Write-Host "✓ requests package is installed" -ForegroundColor Green

# Step 3: Create directory
Write-Host "[3/5] Creating vpn_monitor directory..." -ForegroundColor Cyan
$installPath = "C:\vpn_monitor"
if (-NOT (Test-Path $installPath)) {
    New-Item -ItemType Directory -Path $installPath -Force | Out-Null
}
Write-Host "✓ Directory ready at: $installPath" -ForegroundColor Green

# Step 4: Run initial setup
Write-Host "[4/5] Running initial VPN check setup..." -ForegroundColor Cyan
Write-Host "Note: If this is your first run, send a message to your Telegram bot first!" -ForegroundColor Yellow
Write-Host ""

# Check if vpn_check.py exists
$scriptPath = Join-Path $installPath "vpn_check.py"
if (Test-Path $scriptPath) {
    Write-Host "Running VPN check..." -ForegroundColor Yellow
    python $scriptPath check
} else {
    Write-Host "WARNING: vpn_check.py not found at $scriptPath" -ForegroundColor Yellow
    Write-Host "Please copy vpn_check.py to $installPath first" -ForegroundColor Yellow
}

# Step 5: Create batch scripts
Write-Host ""
Write-Host "[5/5] Creating batch scripts..." -ForegroundColor Cyan

$batchLoop = @'
@echo off
cd /d C:\vpn_monitor
python -c "import requests" >nul 2>&1
if %errorlevel% neq 0 (
    echo Installing requests...
    pip install requests
)
python vpn_check.py loop
pause
'@

$batchCheck = @'
@echo off
cd /d C:\vpn_monitor
python vpn_check.py check >> C:\vpn_monitor\vpn_check_last_run.log 2>&1
'@

$batchLoop | Out-File -FilePath "$installPath\run_loop.bat" -Encoding ASCII
$batchCheck | Out-File -FilePath "$installPath\run_check.bat" -Encoding ASCII

Write-Host "✓ Batch scripts created" -ForegroundColor Green

# Summary
Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "  Setup Complete!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Cyan
Write-Host "1. Copy vpn_check.py to: $installPath" -ForegroundColor White
Write-Host "2. Run loop mode (for testing):" -ForegroundColor White
Write-Host "   $installPath\run_loop.bat" -ForegroundColor Yellow
Write-Host "3. Add to Task Scheduler (production):" -ForegroundColor White
Write-Host "   - Open Task Scheduler (Win+R > taskschd.msc)" -ForegroundColor Yellow
Write-Host "   - Create task to run: $installPath\run_loop.bat" -ForegroundColor Yellow
Write-Host ""
Write-Host "For detailed guide, see: WINDOWS_SETUP_GUIDE.md" -ForegroundColor Cyan
