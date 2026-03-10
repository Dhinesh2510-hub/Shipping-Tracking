# Auto-Startup Setup Guide - Complete Instructions

## Overview
This guide explains how to set up your Shipping Tracking application to **automatically start and connect** after a system shutdown or computer restart.

## Architecture
```
System Boot
    ↓
[1] Backend API starts (Windows Service) → Port 8000
    ↓
[2] Frontend Dev Server starts (Windows Service) → Port 5173
    ↓
[3] Frontend automatically connects to Backend via proxy
    ↓
Application Ready at: http://localhost:5173
```

---

## Quick Setup (Recommended)

### Step 1: Run Auto-Startup Setup
```powershell
# Right-click PowerShell → "Run as Administrator"
cd "d:\SD card\Shipping Tracking"

# Run the complete setup script
.\setup_autostartup_complete.ps1
```

**This script will:**
- ✓ Download NSSM (service manager)
- ✓ Install Backend as Windows Service (auto-start enabled)
- ✓ Install Frontend as Windows Service (auto-start enabled)
- ✓ Install Celery (optional, for notifications)
- ✓ Verify all services are running

**Total time:** 5-10 minutes

---

## What Gets Installed

### Windows Services Created:

| Service | Port | What It Does | Auto-Start |
|---------|------|-------------|----|
| **TrackPortBackend** | 8000 | FastAPI backend API server | ✓ Yes |
| **TrackPortFrontend** | 5173 | React.js frontend (Vite dev server) | ✓ Yes |
| **TrackPortCelery** | (queue) | Background task processor | ✓ Yes |

### Configuration Stored:
- **Backend:** `backend/.env`
  - Google Maps API key ✓
  - Database URL ✓
  - Redis connection ✓
  - SMTP email settings ✓
  
- **Frontend:** `frontend/.env`
  - Google Maps API key ✓
  - Backend URL: `http://localhost:8000` ✓

---

## Auto-Startup Process (After Reboot)

### Timeline:
| Time | Event | Status |
|------|-------|--------|
| 0 sec | System boots | ... |
| 2-3 sec | Backend starts (Windows Service) | 🔄 |
| 4-5 sec | Frontend starts (Windows Service) | 🔄 |
| 6-10 sec | All services ready | ✓ Ready |

### Result:
✓ Backend API ready at `http://localhost:8000/docs`
✓ Frontend ready at `http://localhost:5173`
✓ Frontend automatically connects to backend

---

## Access After Startup

### User Interface:
```
Browser: http://localhost:5173
```

### API Documentation:
```
Swagger UI: http://localhost:8000/docs
ReDoc: http://localhost:8000/redoc
```

### WebSocket Connection:
```
Automatic via frontend
ws://localhost:8000/ws
```

---

## Manual Service Management

### Check Service Status:
```powershell
Get-Service TrackPortBackend, TrackPortFrontend
```

### Start Services Manually:
```powershell
Start-Service TrackPortBackend
Start-Service TrackPortFrontend
```

### Stop Services:
```powershell
Stop-Service TrackPortBackend
Stop-Service TrackPortFrontend
```

### View Service Logs:
```powershell
# Backend logs:
Get-Content logs\backend.log -Tail 50

# Frontend logs:
Get-Content logs\frontend.log -Tail 50
```

### Restart a Service:
```powershell
Restart-Service TrackPortBackend
Restart-Service TrackPortFrontend
```

---

## Testing Auto-Startup

### Method 1: Restart Computer (Full Test)
```
1. Run: Restart-Computer
2. Wait for system to boot
3. Open http://localhost:5173 (should work immediately)
4. Create a shipment to verify backend connection
```

### Method 2: Manual Service Stop/Start
```powershell
# Stop services
Stop-Service TrackPortBackend, TrackPortFrontend

# Wait 5 seconds
Start-Sleep -Seconds 5

# Start services
Start-Service TrackPortBackend, TrackPortFrontend

# Wait 5 seconds and visit http://localhost:5173
```

### Method 3: Check Service Startup Type
```powershell
Get-Service TrackPortBackend | Select-Object Name, StartType

# Should show: Start Type = Automatic
```

---

## Troubleshooting

### Problem: Frontend can't connect to Backend

**Solution 1:** Check Backend is running
```powershell
Get-Service TrackPortBackend | Select-Object Status
# Should show: Status = Running
```

**Solution 2:** Check logs
```powershell
Get-Content logs\backend.log -Tail 20
```

**Solution 3:** Test Backend manually
```
Open: http://localhost:8000/docs
Should show OpenAPI documentation
```

### Problem: Services don't start after boot

**Check startup type:**
```powershell
Get-Service TrackPortBackend | Select-Object Name, StartType
Get-Service TrackPortFrontend | Select-Object Name, StartType

# Should both show: StartType = Automatic
```

**Manually set to Automatic:**
```powershell
Set-Service -Name TrackPortBackend -StartupType Automatic
Set-Service -Name TrackPortFrontend -StartupType Automatic
```

**Start services:**
```powershell
Start-Service TrackPortBackend, TrackPortFrontend
```

### Problem: Port already in use

**Find what's using port 8000:**
```powershell
netstat -ano | findstr :8000
```

**Find what's using port 5173:**
```powershell
netstat -ano | findstr :5173
```

**Kill process using port:**
```powershell
Get-Process | Where-Object {$_.MainWindowTitle -like "*vite*"} | Stop-Process -Force
```

### Problem: npm dependencies missing

**Reinstall dependencies:**
```powershell
cd frontend
npm install
cd ..
```

---

## Environment Variables (Persistence)

### Backend (.env file):
```dotenv
DATABASE_URL=sqlite:///./shipping.db
REDIS_URL=redis://localhost:6379/0
GOOGLE_MAPS_API_KEY=AIzaSyBV3epF9qx2JphGtcg52VppppYFFGHYT0c
SECRET_KEY=your-super-secret-key-change-it-in-production
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
```

### Frontend (.env file):
```dotenv
VITE_GOOGLE_MAPS_API_KEY=AIzaSyBV3epF9qx2JphGtcg52VppppYFFGHYT0c
VITE_API_BASE_URL=http://localhost:8000
VITE_API_TIMEOUT=30000
```

**Note:** These are stored permanently on your system disk, so they persist across restarts.

---

## Uninstall Auto-Startup

### Remove Backend Service:
```powershell
nssm\nssm.exe remove TrackPortBackend confirm
```

### Remove Frontend Service:
```powershell
nssm\nssm.exe remove TrackPortFrontend confirm
```

### Remove Celery Service (if installed):
```powershell
nssm\nssm.exe remove TrackPortCelery confirm
```

---

## Verification Checklist

- [ ] `setup_autostartup_complete.ps1` ran successfully
- [ ] Backend service installed: `Get-Service TrackPortBackend`
- [ ] Frontend service installed: `Get-Service TrackPortFrontend`
- [ ] Backend is running: `Get-Service TrackPortBackend | Select Status`
- [ ] Frontend is running: `Get-Service TrackPortFrontend | Select Status`
- [ ] Both services set to Automatic startup
- [ ] Backend API accessible at `http://localhost:8000/docs`
- [ ] Frontend accessible at `http://localhost:5173`
- [ ] Frontend connects to backend without errors
- [ ] Restarted computer and services auto-started

---

## Support

### View Technical Details:
- Backend logs: `logs/backend.log`
- Frontend logs: `logs/frontend.log`

### Check NSSM Management:
```powershell
# List all NSSM services:
nssm\nssm.exe list

# Edit service configuration:
nssm\nssm.exe edit TrackPortBackend
nssm\nssm.exe edit TrackPortFrontend
```

---

## Key Takeaways

✓ **Both services auto-start on system boot**
✓ **Frontend automatically connects to backend**
✓ **Configuration persists in .env files**
✓ **Services auto-restart if they crash**
✓ **No manual intervention needed after setup**
✓ **Access at http://localhost:5173 immediately after boot**

---

Last Updated: March 4, 2026
