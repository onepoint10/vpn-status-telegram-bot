# Windows Production Setup - Complete Package

## 📦 Files Included

### 1. **WINDOWS_QUICK_START.md** ⭐ START HERE
   - 5-minute quick setup guide
   - Command reference
   - Troubleshooting common issues
   - For: Everyone (quick reference)

### 2. **WINDOWS_SETUP_GUIDE.md** 📖 DETAILED GUIDE
   - Step-by-step installation instructions
   - Python setup and verification
   - Task Scheduler configuration (2 methods)
   - Windows Service setup (using NSSM)
   - Production checklist
   - For: System administrators (comprehensive)

### 3. **run_loop.bat** 🔄 CONTINUOUS MONITORING
   - Runs the VPN monitor in loop mode
   - Checks VPN every 10 seconds
   - Listens for `/status` commands
   - Auto-installs missing dependencies
   - Place in: `C:\vpn_monitor\run_loop.bat`
   - Run: Double-click or via Task Scheduler

### 4. **run_check.bat** ✓ SINGLE CHECK
   - Runs one VPN check
   - Logs result to file
   - For Task Scheduler (periodic execution)
   - Place in: `C:\vpn_monitor\run_check.bat`
   - Usage: Run every 5-10 minutes via Task Scheduler

### 5. **setup.ps1** 🛠️ AUTOMATED SETUP
   - PowerShell setup assistant
   - Checks Python installation
   - Installs dependencies
   - Creates batch scripts automatically
   - Run as Administrator
   - Command: `powershell -ExecutionPolicy Bypass -File setup.ps1`

### 6. **VPN_Monitor_Loop.xml** 📋 TASK SCHEDULER CONFIG
   - Pre-configured Task Scheduler XML
   - Imports to create automated task
   - Runs at system startup
   - Import via: `schtasks /create /tn "VPN Monitor" /xml VPN_Monitor_Loop.xml`

---

## 🚀 Quick Setup (Choose One)

### Option A: Quick Start (Manual)
1. Install Python 3.8+
2. Install requests: `pip install requests`
3. Create `C:\vpn_monitor\`
4. Copy `vpn_check.py` to `C:\vpn_monitor\`
5. Run: `python C:\vpn_monitor\vpn_check.py loop`

### Option B: Automated (PowerShell)
1. Right-click PowerShell → Run as Administrator
2. Run: `powershell -ExecutionPolicy Bypass -File setup.ps1`
3. Follow prompts

### Option C: Production (Task Scheduler)
1. Complete Option A or B
2. Open Task Scheduler (`taskschd.msc`)
3. Import `VPN_Monitor_Loop.xml`
4. Or create task manually (see WINDOWS_SETUP_GUIDE.md)

---

## 📋 Pre-Deployment Checklist

- [ ] Python 3.8+ installed (`python --version`)
- [ ] requests package installed (`pip install requests`)
- [ ] `vpn_check.py` copied to `C:\vpn_monitor\`
- [ ] Telegram bot token verified in script
- [ ] Chat ID obtained (send message to bot first)
- [ ] Batch scripts in place (`run_loop.bat`)
- [ ] Task Scheduler configured
- [ ] Test: `/status` command works in Telegram
- [ ] Test: Loop mode runs without errors
- [ ] Logging configured (optional)

---

## 🔧 Configuration

Edit `C:\vpn_monitor\vpn_check.py` (lines 29-77):

```python
# Line 29: Your server's ISP IP (when VPN is OFF)
NO_VPN_STATIC_IP = "12.34.56.78"

# Line 32: Host to ping for connectivity check
PING_CHECK_TARGET = "google.com"

# Line 76: Interval between checks (seconds)
CHECK_INTERVAL = 10

# Line 60: Request timeout (seconds)
REQUEST_TIMEOUT = 10

# Line 63: Ping timeout (seconds)
PING_TIMEOUT = 3
```

---

## 🎯 Production Deployment

### Minimal Setup (Periodic checks)
```batch
REM Task Scheduler - every 10 minutes
C:\vpn_monitor\run_check.bat
```

### Recommended Setup (Always monitoring)
```batch
REM Windows Service or Task Scheduler (at startup)
C:\vpn_monitor\run_loop.bat
```

### High Availability (Redundant servers)
- Deploy to multiple servers
- Each sends status to same Telegram chat
- Central monitoring dashboard via Telegram

---

## 📊 Monitoring

### In Telegram Bot
- Send `/status` → Get current VPN status
- Automatic notifications when VPN status changes
- No manual intervention needed

### In Windows
```powershell
# Check if running
Get-Process python | Where-Object {$_.CommandLine -match "vpn_check"}

# View status file
cat $env:USERPROFILE\.vpn_monitor\vpn_status.txt

# View recent logs (if enabled)
cat C:\vpn_monitor\vpn_monitor.log -Tail 50
```

---

## 🐛 Support & Troubleshooting

### Problem: "Python not found"
- Install Python from python.org
- Check "Add Python to PATH" during installation
- Restart PowerShell/CMD after installation

### Problem: "requests module not found"
- Run: `pip install requests --upgrade`
- Verify: `python -c "import requests; print('OK')"`

### Problem: Chat ID not working
1. Send any message to your Telegram bot
2. Run: `python C:\vpn_monitor\vpn_check.py check`
3. Check if config created: `cat $env:USERPROFILE\.vpn_monitor\telegram_config.txt`

### Problem: Task Scheduler won't run
1. Right-click task → Run manually (test)
2. Check "Run with highest privileges"
3. Check "Run whether user is logged in or not"
4. Enable network availability trigger

### Problem: Script keeps exiting
- Run interactively first to see errors:
  ```powershell
  python C:\vpn_monitor\vpn_check.py loop
  ```
- Check system logs (Event Viewer)
- Enable logging to file

---

## 🎓 Documentation

- **WINDOWS_QUICK_START.md** - Quick reference (5 min read)
- **WINDOWS_SETUP_GUIDE.md** - Full setup guide (15 min read)
- **vpn_check.py** - Script documentation (in comments)
- **This file** - Complete package overview

---

## 📋 File Manifest

```
Windows_Production_Setup/
├── WINDOWS_QUICK_START.md          (Quick reference - START HERE)
├── WINDOWS_SETUP_GUIDE.md          (Detailed guide)
├── DEPLOYMENT_GUIDE.md             (This file)
├── vpn_check.py                    (Main script - REQUIRED)
├── run_loop.bat                    (Continuous monitoring)
├── run_check.bat                   (Single check)
├── setup.ps1                       (Automated setup)
└── VPN_Monitor_Loop.xml            (Task Scheduler import)
```

---

## ✅ Success Criteria

Your setup is production-ready when:

1. ✅ `vpn_check.py check` runs without errors
2. ✅ Chat ID is saved in `~\.vpn_monitor\telegram_config.txt`
3. ✅ `/status` command works in Telegram
4. ✅ `vpn_check.py loop` runs continuously
5. ✅ Task Scheduler/Service starts automatically
6. ✅ VPN status changes trigger Telegram notifications
7. ✅ `/status` commands are processed in real-time

---

**Deploy Status:** Ready for Production ✅  
**Last Updated:** October 22, 2025  
**Version:** 1.0  
**Tested On:** Windows 10/11, Python 3.8+
