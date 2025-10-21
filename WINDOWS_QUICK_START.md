# Windows VPN Monitor - Quick Start Reference

## TL;DR - 5 Minute Setup

### 1. Prerequisites
```powershell
# Install Python 3.8+
# Check installation
python --version

# Install requests
pip install requests
```

### 2. Create Directory & Copy Script
```powershell
mkdir C:\vpn_monitor
# Copy vpn_check.py to C:\vpn_monitor\
```

### 3. Setup Chat ID (First Time Only)
```powershell
cd C:\vpn_monitor

# Send a message to your Telegram bot first!
# Then run:
python vpn_check.py check
```

### 4. Run Loop (Testing)
```powershell
python C:\vpn_monitor\vpn_check.py loop
```

### 5. Add to Task Scheduler (Production)
```powershell
# Copy run_loop.bat to C:\vpn_monitor\

# Open Task Scheduler
taskschd.msc

# Right-click "Task Scheduler Library" → Create Basic Task
# Name: VPN Monitor
# Trigger: At system startup
# Action: Start C:\vpn_monitor\run_loop.bat
# ✓ Run with highest privileges
# ✓ Run whether user is logged in or not
```

---

## File Structure

```
C:\vpn_monitor\
├── vpn_check.py              (Main script - REQUIRED)
├── run_loop.bat              (Start loop - REQUIRED for automation)
├── run_check.bat             (Single check - optional)
├── setup.ps1                 (Setup assistant - optional)
└── vpn_monitor.log           (Created automatically if logging enabled)

~\.vpn_monitor\               (Auto-created by script)
├── vpn_status.txt            (Current VPN status)
└── telegram_config.txt       (Saved Chat ID)
```

---

## Commands Reference

```powershell
# Run VPN check once
python C:\vpn_monitor\vpn_check.py check

# Get current status and send to Telegram
python C:\vpn_monitor\vpn_check.py status

# Run continuous loop (VPN check every 10s + listen for /status)
python C:\vpn_monitor\vpn_check.py loop

# Listen for Telegram commands only (old mode)
python C:\vpn_monitor\vpn_check.py listen

# Show help
python C:\vpn_monitor\vpn_check.py help
```

---

## Troubleshooting

### Python not found
```powershell
# Add Python to PATH manually:
$env:Path += ";C:\Users\YourUsername\AppData\Local\Programs\Python\Python313"
python --version
```

### requests module not found
```powershell
pip install requests --upgrade
```

### Chat ID not working
1. Send a message to your Telegram bot (any text)
2. Run check again
3. Verify chat ID saved:
   ```powershell
   cat $env:USERPROFILE\.vpn_monitor\telegram_config.txt
   ```

### Service won't start
```powershell
# Run manually to see errors:
python C:\vpn_monitor\vpn_check.py check

# Check Task Scheduler for error logs:
# Task Scheduler → VPN Monitor → History
```

### View recent status
```powershell
# Check current status file
cat $env:USERPROFILE\.vpn_monitor\vpn_status.txt

# Check last run log (if enabled)
cat C:\vpn_monitor\vpn_check_last_run.log -Tail 20
```

### Enable logging
Edit `run_loop.bat`:
```batch
python vpn_check.py loop >> C:\vpn_monitor\vpn_monitor.log 2>&1
```

---

## Environment Variables (Optional)

Edit `C:\vpn_monitor\vpn_check.py` (lines 29-37):

```python
NO_VPN_STATIC_IP = "YOUR.ACTUAL.IP"    # Your ISP IP when VPN is OFF
PING_CHECK_TARGET = "google.com"       # Any reliable domain
CHECK_INTERVAL = 10                    # Seconds between checks
REQUEST_TIMEOUT = 10                   # Timeout for API requests
PING_TIMEOUT = 3                       # Timeout for ping
```

---

## Monitoring

### Check if running
```powershell
Get-Process python | Where-Object {$_.CommandLine -match "vpn_check"}

# Or in Task Scheduler:
Get-ScheduledTask -TaskName "VPN Monitor" | Get-ScheduledTaskInfo
```

### Receive notifications in Telegram
- Send `/status` to your bot at any time
- You'll get current VPN status
- Automatic notifications when VPN status changes

### Stop the script
```powershell
# If running manually
# Press Ctrl+C

# If running as service/task
Stop-Process -Name python -Force

# Or in Task Scheduler:
# Right-click task → Disable
# Or: Stop-ScheduledTask -TaskName "VPN Monitor"
```

---

## For System Admins

### Deploy to multiple servers (using Ansible/PSRemoting)
```powershell
$servers = "server1", "server2", "server3"

foreach ($server in $servers) {
    Invoke-Command -ComputerName $server -ScriptBlock {
        mkdir C:\vpn_monitor -Force
        python -m pip install requests
        # Copy vpn_check.py to C:\vpn_monitor\
    }
}
```

### Centralized logging (optional)
Redirect all output to central log server:
```batch
python vpn_check.py loop >> \\central_server\logs\vpn_monitor_%COMPUTERNAME%.log 2>&1
```

---

**Last Updated:** October 22, 2025  
**Version:** 1.0
