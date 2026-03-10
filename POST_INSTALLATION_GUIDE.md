# Post-Installation Setup Guide

## Complete Setup Checklist

After running `setup_automatic.ps1`, follow these steps to make everything work:

### ✅ Step 1: Verify Services Installed (Immediate)

```powershell
# Open PowerShell as Administrator and run:
Get-Service redis, TrackPortBackend, TrackPortCelery | Select Name, Status, StartType

# All should show Status = "Running" and StartType = "Automatic"
```

**Expected Output:**
```
Name              Status StartType
----              ------ ---------
redis             Running Automatic
TrackPortBackend  Running Automatic
TrackPortCelery   Running Automatic
```

If any show "Stopped", restart it:
```powershell
Start-Service -Name TrackPortBackend
Start-Service -Name TrackPortCelery
```

---

### ✅ Step 2: Configure Gmail for Email Notifications (Critical)

Your notification system is ready but needs Gmail credentials to send emails.

#### 2a. Generate Gmail App Password

1. Go to your Google Account: https://myaccount.google.com/
2. Click **Security** (left sidebar)
3. Under "Signing in to Google", enable **2-Step Verification** (if not already done)
4. After 2FA is enabled, go back to Security
5. Look for **App passwords** near the bottom
6. Select:
   - App: **Mail**
   - Device: **Windows Computer**
7. Google will generate a 16-character password (8 characters + space + 8 characters)
8. **Copy this password exactly** (it looks like: `pxbn gxry zkmt uzoh`)

#### 2b. Update .env File

```powershell
# Open backend\.env file in your editor
# Find these lines:
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password-here

# Replace with your actual Gmail:
SMTP_USER=your.actual.email@gmail.com
SMTP_PASSWORD=pxbn gxry zkmt uzoh
```

**IMPORTANT:** Type the password exactly as Google gave it (including the space)

#### 2c. Restart Backend Service

```powershell
Restart-Service TrackPortBackend -Force
Start-Sleep -Seconds 3

# Verify it restarted
Get-Service TrackPortBackend | Select Status
```

---

### ✅ Step 3: Test the System is Working

#### 3a. Check All Services Running

```powershell
# Terminal 1: Check service status
Get-Service redis, TrackPortBackend, TrackPortCelery | Select Name, Status

# Terminal 2: Monitor Backend logs
Get-Content logs\backend.log -Wait -Tail 50
```

#### 3b. Test Backend API

Open browser and go to: **http://localhost:8000/docs**

You should see the Swagger UI with all API endpoints. If it loads, backend is working! ✅

#### 3c. Test Frontend

Open browser and go to: **http://localhost:5173**

You should see the login page. Leave it open for next step.

#### 3d. Login to System

1. In the frontend, login with admin credentials:
   - Email: `admin@example.com`
   - Password: `securepassword123` (or whatever you configured)

2. You should see the Dashboard with an empty shipments list.

---

### ✅ Step 4: Test Notification System

#### 4a. Create Test Shipment with Email

1. Click **Add Shipment** button
2. Fill in form:
   - **Shipment ID:** TEST-001
   - **Origin:** New York, NY
   - **Destination:** Los Angeles, CA
   - **Status:** picked_up
   - **Current Lat/Long:** 40.7128, -74.0060
   - **Customer Email:** your-test-email@gmail.com *(IMPORTANT: Use an email you can check)*
   - **Customer Phone:** +1234567890
3. Click **Save Shipment**

#### 4b. Trigger Test Notification

```powershell
# Get the shipment ID from the dashboard (or use TEST-001)
# Replace {shipment_id} with your actual ID

# Method 1: Using Swagger API
# 1. Go to http://localhost:8000/docs
# 2. Find "POST /notifications/test/{shipment_id}"
# 3. Click Try it out
# 4. Enter shipment_id: TEST-001
# 5. Click Execute

# Method 2: Using curl in PowerShell
curl -X POST "http://localhost:8000/api/v1/notifications/test/TEST-001" `
  -H "Authorization: Bearer YOUR_JWT_TOKEN" `
  -H "Content-Type: application/json"
```

#### 4c. Check Email Received

1. Check your test email inbox (might be in Spam for first send)
2. You should get an email with:
   - **Subject:** [TrackPort] Shipment Status Update
   - **Body:** HTML formatted with shipment details, current location, delivery time estimate, progress bar
   - **Status badge:** Color-coded (Blue=In Transit, Orange=Delayed, Green=Delivered)

**Expected Email Content:**
```
📦 Your Shipment is Being Tracked
Shipment ID: TEST-001
Status: Picked Up ✅
Current Location: New York, NY
Delivery Time: 2 days remaining
Progress: 0% (Just picked up)
```

---

### ✅ Step 5: Test Live Notifications on Dashboard

1. **Terminal 1:** Monitor Celery worker activity
   ```powershell
   Get-Content logs\celery.log -Wait -Tail 50
   ```

2. **Browser 1:** Keep dashboard open at http://localhost:5173

3. **Terminal 2:** Change shipment status
   ```powershell
   cd backend
   python
   ```
   
   ```python
   from app.database import get_db
   from app.models.models import Shipment
   from sqlalchemy import update
   
   with next(get_db()).begin() as db:
       db.execute(update(Shipment).where(Shipment.id == "TEST-001").values(status="in_transit"))
   ```

4. **Watch for:**
   - Dashboard shows real-time update
   - Celery processes notification task (check logs)
   - Email notification sent to customer
   - In-app notification appears (bell icon)

---

### ✅ Step 6: System Reboot Test (Verify Auto-Start)

**This confirms services auto-start after system shutdown:**

```powershell
# Method 1: Shutdown
Restart-Computer

# After computer restarts:
# 1. Wait 30 seconds for services to auto-start
# 2. Open PowerShell
# 3. Run:
Get-Service redis, TrackPortBackend, TrackPortCelery

# All should show Status = "Running" (meaning auto-start worked!)

# 4. Test in browser: http://localhost:5173
```

---

## Troubleshooting

### Email not sending?

```powershell
# 1. Check Backend logs for SMTP errors
Get-Content logs\backend.log | Select-String "SMTP|email"

# 2. Verify Gmail app password in .env
type backend\.env | Select-String "SMTP_PASSWORD"

# 3. Test Gmail password manually
# (Go to https://myaccount.google.com/apppasswords and regenerate)

# 4. Restart backend service
Restart-Service TrackPortBackend -Force
```

### Services not starting?

```powershell
# Check what's preventing start
Get-Service TrackPortBackend | Format-List *

# Check logs for errors
Get-Content logs\backend.log

# Manual test of backend
cd backend
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
# (Should show "Application startup complete")
```

### Backend won't connect to Redis?

```powershell
# 1. Check Redis service
Get-Service redis

# 2. Test Redis connectivity
redis-cli ping
# Should return: PONG

# 3. Check Redis is on localhost:6379
redis-cli info server

# 4. Verify REDIS_URL in .env
type backend\.env | Select-String "REDIS_URL"
# Should be: redis://localhost:6379/0
```

### Celery not processing tasks?

```powershell
# 1. Check if Celery service is running
Get-Service TrackPortCelery

# 2. Check Celery logs for errors
Get-Content logs\celery.log

# 3. Manual test Celery worker
cd backend
python -A app.tasks.celery_app worker --loglevel=info
# (Should show "celery@... ready to accept tasks")

# 4. Restart if needed
Restart-Service TrackPortCelery -Force
```

### Can't access dashboard at localhost:5173?

```powershell
# Frontend might not be running. Start it manually:
cd frontend
npm install  (if first time)
npm run dev

# Or check if port 5173 is already in use:
netstat -ano | findstr :5173
```

---

## Monitoring Going Forward

### Daily checks:

```powershell
# Terminal command to check all services:
Get-Service redis, TrackPortBackend, TrackPortCelery

# Boot up script (save as check_system.ps1):
Write-Host "🔍 System Status Check" -ForegroundColor Cyan
Get-Service redis, TrackPortBackend, TrackPortCelery | Format-Table Name, Status, StartType
Write-Host ""

$backend = Get-Service TrackPortBackend
$celery = Get-Service TrackPortCelery
$redis = Get-Service redis

if ($backend.Status -eq "Running" -and $celery.Status -eq "Running" -and $redis.Status -eq "Running") {
    Write-Host "✅ All systems operational!" -ForegroundColor Green
} else {
    Write-Host "⚠️  Some services not running" -ForegroundColor Yellow
}
```

### Weekly maintenance:

1. **Check logs for errors:**
   ```powershell
   Get-Content logs\backend.log | Select-String "ERROR|Exception" | Measure-Object
   Get-Content logs\celery.log | Select-String "ERROR|Exception" | Measure-Object
   ```

2. **Restart services weekly:**
   ```powershell
   Restart-Service redis
   Restart-Service TrackPortBackend
   Restart-Service TrackPortCelery
   ```

3. **Monitor system resources:**
   ```powershell
   Get-Process | Where-Object {$_.ProcessName -like "*redis*" -or $_.ProcessName -like "*python*"} | Format-Table ProcessName, CPU, Memory
   ```

---

## Useful Commands Reference

| Task | Command |
|------|---------|
| View Backend API docs | http://localhost:8000/docs |
| View Frontend dashboard | http://localhost:5173 |
| Check all services | `Get-Service redis, TrackPortBackend, TrackPortCelery` |
| Start all services | `Start-Service redis, TrackPortBackend, TrackPortCelery` |
| Stop all services | `Stop-Service redis, TrackPortBackend, TrackPortCelery -Force` |
| Restart specific service | `Restart-Service TrackPortBackend -Force` |
| View backend logs | `Get-Content logs\backend.log -Tail 100` |
| View celery logs | `Get-Content logs\celery.log -Tail 100` |
| Monitor logs live | `Get-Content logs\backend.log -Wait -Tail 50` |
| Test Redis | `redis-cli ping` |
| Test email config | Use Swagger at http://localhost:8000/docs |

---

## Next Steps After Verification

✅ **Once everything is working:**

1. **Deploy to production:**
   - Use Docker Compose: `docker-compose up -d`
   - Or keep Windows services (for development/small deployment)

2. **Configure for production:**
   - Use PostgreSQL instead of SQLite
   - Set DEBUG=False in .env
   - Configure proper HTTPS/SSL
   - Set up automated database backups

3. **Set up monitoring:**
   - Monitor service health
   - Track notification delivery rates
   - Log shipment status changes

4. **Add more shipments:**
   - Use the UI to add shipments
   - Update their status to trigger notifications
   - Watch notifications flow through the system

---

## Support Contacts

- **Need help?** Check logs first: `logs/backend.log` and `logs/celery.log`
- **Email not sending?** Verify Gmail app password in `backend/.env`
- **Services won't start?** Run `Get-Service <name>` to check status, check logs for errors
- **Want to disable/remove services?** Run PowerShell as Admin:
  ```powershell
  Stop-Service TrackPortBackend, TrackPortCelery
  & ".\nssm\nssm.exe" remove TrackPortBackend confirm
  & ".\nssm\nssm.exe" remove TrackPortCelery confirm
  ```

**Your TrackPort shipping notification system is now ready for 24/7 operation! 🚀**
