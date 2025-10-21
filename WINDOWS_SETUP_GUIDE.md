# VPN Status Monitor - Windows Production Setup Guide

## Prerequisites

1. **Python 3.8+** installed on your Windows server
   - Download from: https://www.python.org/downloads/
   - ✅ Check "Add Python to PATH" during installation
   - Verify: Open PowerShell and run `python --version`

2. **requests** package installed
   ```powershell
   pip install requests
   ```

3. **Telegram Bot Token** and **Chat ID** (already in script)

---

## Step 1: Copy Script to Windows Server

### Option A: Using PowerShell
```powershell
# Create directory
New-Item -ItemType Directory -Path "C:\vpn_monitor" -Force

# Copy the vpn_check.py file to C:\vpn_monitor\
# You can use SCP, RDP, or copy manually
```

### Option B: Create via PowerShell
If you have the script on another machine, use SCP:
```powershell
scp C:\local\path\vpn_check.py your_server:/C$/vpn_monitor/
```

---

## Step 2: First Run - Setup Chat ID

Open **PowerShell as Administrator** and run:

```powershell
cd C:\vpn_monitor
python vpn_check.py check
```

**Expected output:**
```
Chat ID not found in config. Attempting to fetch from incoming messages...
No incoming messages found. Please send a message to your bot first.
Failed to initialize Chat ID. Please send a message to your bot and try again.
```

### What to do:
1. Send **any message** to your Telegram bot (e.g., "/start" or "hello")
2. Run the command again:
   ```powershell
   python vpn_check.py check
   ```
3. Chat ID should now be saved in: `C:\Users\YourUsername\.vpn_monitor\telegram_config.txt`

---

## Step 3: Run in Loop Mode (Recommended)

### Option A: Interactive Testing
```powershell
cd C:\vpn_monitor
python vpn_check.py loop
```

You should see:
```
Chat ID loaded from config: XXXXXXXXX
[Background] VPN check loop started. Running every 10 seconds...
[Background] Press Ctrl+C to stop.

[HH:MM:SS] Running VPN check...
[Telegram] Listener started. Waiting for /status commands...
...
```

Press **Ctrl+C** to stop.

### Option B: Run as Windows Service (Using NSSM)

**Install NSSM** (Non-Sucking Service Manager):
```powershell
# Download from: https://nssm.cc/download
# Extract to C:\Program Files\nssm

# Create service
cd "C:\Program Files\nssm\win64"
.\nssm install VPNMonitor "C:\Python313\python.exe" "C:\vpn_monitor\vpn_check.py loop"

# Start service
.\nssm start VPNMonitor

# View service status
.\nssm status VPNMonitor

# Stop service
.\nssm stop VPNMonitor
```

---

## Step 4: Windows Task Scheduler (Alternative to Service)

### Option 1: Run Loop Continuously

**Create a batch file** at `C:\vpn_monitor\run_loop.bat`:
```batch
@echo off
cd C:\vpn_monitor
python vpn_check.py loop
pause
```

**Add to Task Scheduler:**
1. Open **Task Scheduler** (Win+R → `taskschd.msc`)
2. Click **Create Basic Task**
3. **Name:** VPN Monitor Loop
4. **Trigger:** At system startup
5. **Action:** Start a program
   - Program: `C:\vpn_monitor\run_loop.bat`
   - Start in: `C:\vpn_monitor`
6. ✅ Check **Run with highest privileges**
7. Click **Finish**

### Option 2: Run Check Every 10 Minutes

**Create a batch file** at `C:\vpn_monitor\run_check.bat`:
```batch
@echo off
cd C:\vpn_monitor
python vpn_check.py check
```

**Add to Task Scheduler:**
1. Open **Task Scheduler** (Win+R → `taskschd.msc`)
2. Click **Create Basic Task**
3. **Name:** VPN Status Check
4. **Trigger:** On a schedule
   - Repeat every: 10 minutes
5. **Action:** Start a program
   - Program: `C:\vpn_monitor\run_check.bat`
   - Start in: `C:\vpn_monitor`
6. ✅ Check **Run with highest privileges** and **Run whether user is logged in or not**
7. Click **Finish**

---

## Step 5: Verify Installation

### Check Log Files
```powershell
# View config directory
ls $env:USERPROFILE\.vpn_monitor\

# View status file
cat $env:USERPROFILE\.vpn_monitor\vpn_status.txt

# View Telegram config
cat $env:USERPROFILE\.vpn_monitor\telegram_config.txt
```

### Test Status Command
```powershell
cd C:\vpn_monitor
python vpn_check.py status
```

You should receive a Telegram message with current VPN status.

---

## Step 6: Configuration (Optional)

Edit `C:\vpn_monitor\vpn_check.py`:

```python
# Line 29: Your server's NO-VPN IP address
NO_VPN_STATIC_IP: str = "YOUR.ACTUAL.SERVER.IP"

# Line 32: Ping target (change if needed)
PING_CHECK_TARGET: str = "google.com"

# Line 76: Check interval in seconds (default: 10)
CHECK_INTERVAL: int = 10
```

---

## Step 7: Monitoring & Troubleshooting

### View Running Processes
```powershell
# Check if Python is running
Get-Process | Where-Object {$_.ProcessName -match "python"}

# Kill if needed
Stop-Process -Name python -Force
```

### Enable Detailed Logging
Create `C:\vpn_monitor\run_loop_with_log.bat`:
```batch
@echo off
cd C:\vpn_monitor
python vpn_check.py loop >> C:\vpn_monitor\vpn_monitor.log 2>&1
pause
```

Then check the log:
```powershell
cat C:\vpn_monitor\vpn_monitor.log -Tail 50
```

### Common Issues

| Issue | Solution |
|-------|----------|
| `ModuleNotFoundError: No module named 'requests'` | Run `pip install requests` |
| `Chat ID not found` | Send a message to your Telegram bot first, then retry |
| Service won't start | Check Task Scheduler History for errors |
| Script stops unexpectedly | Add logging (see above) or run interactively to see errors |
| Firewall blocking | Allow `python.exe` in Windows Firewall |

---

## Step 8: Production Checklist

- [ ] Python 3.8+ installed and in PATH
- [ ] `requests` package installed
- [ ] Script copied to `C:\vpn_monitor\`
- [ ] Chat ID configured (check `~\.vpn_monitor\telegram_config.txt`)
- [ ] `/status` command works (test manually)
- [ ] Loop mode runs without errors (run interactively first)
- [ ] Task Scheduler or service configured
- [ ] Service/task starts on system boot
- [ ] Monitoring is active (check Telegram messages)
- [ ] Logging configured (optional but recommended)

---

## Quick Reference: Commands

```powershell
# Test mode (run once)
python C:\vpn_monitor\vpn_check.py check

# Get status and send to Telegram
python C:\vpn_monitor\vpn_check.py status

# Run continuous loop
python C:\vpn_monitor\vpn_check.py loop

# View help
python C:\vpn_monitor\vpn_check.py help
```

---

## Support

If you encounter issues:
1. Run the script interactively to see full error messages
2. Check the log file (if enabled)
3. Verify Telegram Bot token and Chat ID in the script
4. Ensure network connectivity (ping google.com from PowerShell)

---

**Last Updated:** October 22, 2025
