# 🆘 Troubleshooting Guide

## Common Issues and Solutions

---

## ❌ Redis Connection Error
```
ConnectionError: Cannot connect to redis://localhost:6379/0
SMTPConnectionError: Error connecting to Redis
```

### Solution:
```powershell
# Check if Redis is running
Get-Process redis-server

# If not found, install from:
# https://github.com/microsoftarchive/redis/releases (Windows)
# OR:
choco install redis-64 -y  # If using Chocolatey

# Start Redis manually
redis-server

# Verify it's working
redis-cli ping
# Should return: PONG
```

**Windows Service Method:**
```powershell
# List Windows services
Get-Service redis

# Start Redis service
Start-Service redis

# Check status
Get-Service redis | Select-Object Status
```

---

## ❌ "Port Already in Use" Error
```
Address already in use ('0.0.0.0', 8000)
OSError: [WinError 10048]
```

### Solution:
```powershell
# Find process using port 8000
Get-NetTCPConnection -LocalPort 8000 | Select-Object ProcessId

# Kill the process
Stop-Process -Id <PID> -Force

# Or kill all Python processes
Get-Process python | Stop-Process -Force

# Try different port
cd backend
python -m uvicorn app.main:app --port 8001
```

---

## ❌ Celery Worker Not Processing Tasks
```
celery@DESKTOP-ABC ready.
[tasks]  # EMPTY - no tasks showing
```

### Solution:
```powershell
# Kill and restart Celery
Get-Process celery | Stop-Process -Force

# Restart with debug logging
cd backend
celery -A app.tasks.celery_app worker --loglevel=debug

# Check Redis connection
redis-cli KEYS "*celery*"

# If empty, tasks might not be queued
```

---

## ❌ SMTP/Email Authentication Failed
```
SMTPAuthenticationError: (535, b'5.7.8 Username and password not accepted')
```

### Solution:

**For Gmail:**
```
1. Go to: https://myaccount.google.com
2. Select "Security" from left menu
3. Enable "2-Step Verification" if not already enabled
4. Go to "App passwords"
5. Select "Mail" and "Windows Computer"
6. Copy the 16-character password
7. Update .env file:
   SMTP_USER=your-email@gmail.com
   SMTP_PASSWORD=xxxx xxxx xxxx xxxx
8. Restart backend
```

**For Outlook/Office365:**
```
SMTP_SERVER=smtp.office365.com
SMTP_PORT=587
SMTP_USER=your-email@outlook.com
SMTP_PASSWORD=your-password
```

**For other providers:**
Check their SMTP settings and update `.env` accordingly.

---

## ❌ "Cannot find module" in Node.js
```
Error: Cannot find module 'react'
```

### Solution:
```powershell
cd frontend
npm install  # Install all dependencies

# Or clean install
rm -r node_modules package-lock.json
npm install
```

---

## ❌ Database Lock Error (SQLite)
```
sqlite3.OperationalError: database is locked
```

### Solution:
```powershell
# SQLite doesn't work well with concurrent access
# Use PostgreSQL instead (recommended for production)

# Or: Increase timeout
# Edit backend/app/config.py:
# DATABASE_URL=sqlite:///./shipping.db?timeout=20

# Or: Delete and recreate database
cd backend
rm shipping.db
python -c "from app.database import Base, engine; Base.metadata.create_all(engine)"
```

---

## ❌ Frontend Not Loading
```
Error connecting to API
Cannot reach http://localhost:8000
```

### Solution:
```powershell
# Check if backend is running
Invoke-WebRequest http://localhost:8000/docs

# Check frontend config
# frontend/src/services/api.js should have:
# baseURL: 'http://localhost:8000/api/v1'

# Check CORS settings in backend
# app/main.py should have CORSMiddleware enabled

# Clear cache and reload
# Ctrl+Shift+R in browser (hard refresh)
```

---

## ❌ Notification Not Sending
```
Django log shows task queued but no email sent
Celery shows: "Task received" but then nothing
```

### Solution:

**Check 1: Is Celery worker running?**
```powershell
Get-Process celery
# If empty, worker is not running
.\start_celery.ps1
```

**Check 2: Is Redis receiving tasks?**
```powershell
redis-cli
> KEYS "*celery*"
# Should show task queue entries

# In another terminal:
redis-cli MONITOR
# Watch for activity
```

**Check 3: Are Email settings correct?**
```
Check .env file:
✓ SMTP_SERVER is correct for your email provider
✓ SMTP_PORT matches the server (usually 587 for TLS)
✓ SMTP_USER is your email address
✓ SMTP_PASSWORD matches your app password (not regular password)
```

**Check 4: View Celery Logs**
```powershell
cd backend
celery -A app.tasks.celery_app worker --loglevel=debug
# Should show detailed information about each task
```

---

## ❌ "Module not found" in Python
```
ModuleNotFoundError: No module named 'fastapi'
```

### Solution:
```powershell
cd backend
pip install -r requirements.txt

# If that doesn't work:
pip uninstall -y fastapi celery redis sqlalchemy
pip install fastapi celery redis sqlalchemy
```

---

## ❌ Frontend npm Start Fails
```
npm ERR! Cannot find module
```

### Solution:
```powershell
cd frontend

# Check Node version
node --version  # Should be 14+

# Clear npm cache
npm cache clean --force

# Delete and reinstall
rm -r node_modules package-lock.json
npm install

# Try again
npm run dev
```

---

## ❌ WebSocket Connection Failed
```
WebSocket connection to ws://localhost:8000/ws failed
```

### Solution:
```
1. Check backend is running
2. Check WebSocket endpoint is enabled in app/main.py
3. Check frontend URL in services/api.js
4. Latest browser (older versions don't support WebSockets)
5. Check firewall settings
```

---

## ✅ Still Not Working?

### Collect Debug Info:

```powershell
# 1. Check all services
.\verify_services.ps1

# 2. Collect logs
# From Backend terminal (Ctrl+A, Ctrl+C to select and copy)
# From Celery terminal (same)
# From Frontend terminal (same)
# From Redis CLI:
redis-cli INFO

# 3. Check error messages carefully
# Sometimes the issue is in the output above the error

# 4. Try fresh restart
# Kill all processes:
Get-Process python, celery, node, redis-server | Stop-Process -Force

# Delete temporary files:
cd backend
rm -r __pycache__ app/__pycache__ .pytest_cache *.db

# Start fresh:
.\start_all_services.ps1
```

### Get Help:

1. **Check the logs** - Most errors are in terminal output
2. **Search your error** - Copy exact error message
3. **Check .env file** - Most common issue
4. **Verify services running** - Run `.\verify_services.ps1`
5. **Check file permissions** - Make sure you have read/write access

---

## 🔧 Debug Mode

### Run Backend with Extra Logging:
```powershell
cd backend
python -m uvicorn app.main:app --reload --log-level debug
```

### Run Celery with Debug:
```powershell
cd backend
celery -A app.tasks.celery_app worker --loglevel=debug
```

### Watch Redis Activity:
```powershell
redis-cli MONITOR
# Shows all Redis commands in real-time
```

### Test SMTP Connection:
```powershell
python -c "
import smtplib
server = smtplib.SMTP('smtp.gmail.com', 587)
server.starttls()
server.login('your-email@gmail.com', 'your-app-password')
print('✅ SMTP Connection Successful')
server.quit()
"
```

---

## 🆘 Last Resort: Reset Everything

```powershell
# WARNING: This will reset your database!

# Stop all services
Get-Process python, celery, node, redis-server | Stop-Process -Force

# Clean up
cd backend
rm -r __pycache__ app/__pycache__ .pytest_cache shipping.db

cd ..\frontend
rm -r node_modules .next dist

# Reinstall
cd ..\backend
pip install -r requirements.txt -U

cd ..\frontend
npm install

# Recreate database
cd ..\backend
python -c "from app.database import Base, engine; Base.metadata.create_all(engine); print('✅ Database recreated')"

# Start fresh
..\start_all_services.ps1
```

---

## 📞 Common Issues Summary

| Issue | Cause | Fix |
|-------|-------|-----|
| `redis connection error` | Redis not running | Start Redis or install it |
| `port already in use` | Process already on port | Kill old process or use different port |
| `SMTP authentication failed` | Wrong credentials | Use Gmail App Password, not regular password |
| `no tasks in celery` | Worker not connected to Redis | Restart Celery with debug logging |
| `notification not sending` | SMTP not configured or Celery not running | Check .env and verify services |
| `frontend can't reach API` | Backend not running or CORS issue | Start backend and check CORS settings |
| `websocket connection failed` | Backend not running or WebSocket disabled | Check backend is running and WS enabled |
| `module not found` | Dependencies not installed | Run `pip install -r requirements.txt` |
| `database locked` | SQLite concurrency issue | Use PostgreSQL for production |

---

**Remember: Most issues are solved by:**
1. ✅ Restarting services
2. ✅ Checking `.env` configuration
3. ✅ Verifying all services are running (`.\verify_services.ps1`)
4. ✅ Reading the error message carefully
