# Verification Checklist - Run After setup_automatic.ps1

Copy and paste each command into PowerShell (as Administrator) to verify setup.

## ✅ Step 1: Verify Services Installed

```powershell
# Check if all services exist and are running
Get-Service redis, TrackPortBackend, TrackPortCelery | Select Name, Status, StartType

# Expected output:
# Name              Status StartType
# ----              ------ ---------
# redis             Running Automatic
# TrackPortBackend  Running Automatic
# TrackPortCelery   Running Automatic
```

**If any show "Stopped":**
```powershell
Start-Service -Name TrackPortBackend
Start-Service -Name TrackPortCelery
Start-Service -Name redis
Start-Sleep -Seconds 3
Get-Service redis, TrackPortBackend, TrackPortCelery | Select Status
```

---

## ✅ Step 2: Verify Redis Connection

```powershell
# Test Redis
redis-cli ping

# Expected output: PONG
```

**If it fails:** Redis service not running
```powershell
Start-Service redis
redis-cli ping
```

---

## ✅ Step 3: Verify Backend API is Running

```powershell
# Option 1: Check in browser
# Go to: http://localhost:8000/docs
# You should see Swagger API documentation

# Option 2: Test via PowerShell
curl http://localhost:8000/docs -UseBasicParsing

# Should get HTML response (not error)
```

---

## ✅ Step 4: Verify Logs Exist

```powershell
# Check backend log
Get-Item logs\backend.log

# Should show the file exists and was recently modified

# Check celery log
Get-Item logs\celery.log

# View last 20 lines of backend
Get-Content logs\backend.log -Tail 20

# View last 20 lines of celery
Get-Content logs\celery.log -Tail 20
```

---

## ✅ Step 5: Verify .env Configuration

```powershell
# View the .env file
Get-Content backend\.env

# Check these fields are present:
# - REDIS_URL=redis://localhost:6379/0
# - DATABASE_URL=sqlite:///./shipping.db
# - SMTP_SERVER=smtp.gmail.com
# - SMTP_USER=<your-email>
# - SMTP_PASSWORD=<app-password> (still needs to be updated with real password)
```

---

## ✅ Step 6: Verify Frontend (Optional - Manual)

```powershell
# In browser, go to: http://localhost:5173
# You should see login page
# (Frontend might be stopped if not manually started)
```

**To start frontend manually:**
```powershell
cd frontend
npm install  (first time only)
npm run dev
```

Then check browser: http://localhost:5173

---

## ✅ Step 7: Update Gmail Configuration

**CRITICAL: Email notifications won't work until this is done**

1. **Get Gmail App Password:**
   - Go to https://myaccount.google.com/apppasswords
   - Select: App=Mail, Device=Windows Computer
   - Copy the 16-character password

2. **Update backend\.env:**
   ```powershell
   # Open file with notepad
   notepad backend\.env
   
   # Find these lines:
   # SMTP_USER=your-email@gmail.com
   # SMTP_PASSWORD=your-app-password-here
   
   # Replace with actual values:
   # SMTP_USER=your.actual.email@gmail.com
   # SMTP_PASSWORD=pxbn gxry zkmt uzoh (paste exactly as Google gave it)
   
   # Save and close
   ```

3. **Restart Backend:**
   ```powershell
   Restart-Service TrackPortBackend -Force
   Start-Sleep -Seconds 3
   ```

---

## ✅ Step 8: Full System Check

Run this complete verification:

```powershell
Write-Host "╔═══════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║     TrackPort System Verification             ║" -ForegroundColor Cyan
Write-Host "╚═══════════════════════════════════════════════╝" -ForegroundColor Cyan
Write-Host ""

# Check 1: Services
Write-Host "1️⃣  SERVICES:" -ForegroundColor Yellow
$services = Get-Service redis, TrackPortBackend, TrackPortCelery
foreach ($svc in $services) {
    $status = $svc.Status
    $icon = if ($status -eq "Running") { "✅" } else { "❌" }
    Write-Host "   $icon $($svc.Name): $status"
}
Write-Host ""

# Check 2: Redis
Write-Host "2️⃣  REDIS CONNECTION:" -ForegroundColor Yellow
try {
    $ping = redis-cli ping
    if ($ping -eq "PONG") {
        Write-Host "   ✅ Redis responding: $ping"
    }
} catch {
    Write-Host "   ❌ Redis not responding"
}
Write-Host ""

# Check 3: Backend API
Write-Host "3️⃣  BACKEND API:" -ForegroundColor Yellow
try {
    $response = curl -s http://localhost:8000/docs -UseBasicParsing
    if ($response.StatusCode -eq 200) {
        Write-Host "   ✅ Backend API responding on port 8000"
    }
} catch {
    Write-Host "   ❌ Backend API not responding on port 8000"
}
Write-Host ""

# Check 4: Logs
Write-Host "4️⃣  LOG FILES:" -ForegroundColor Yellow
if (Test-Path logs\backend.log) {
    $size = (Get-Item logs\backend.log).Length
    Write-Host "   ✅ Backend log exists ($([math]::Round($size/1KB))KB)"
} else {
    Write-Host "   ❌ Backend log missing"
}

if (Test-Path logs\celery.log) {
    $size = (Get-Item logs\celery.log).Length
    Write-Host "   ✅ Celery log exists ($([math]::Round($size/1KB))KB)"
} else {
    Write-Host "   ❌ Celery log missing"
}
Write-Host ""

# Check 5: Database
Write-Host "5️⃣  DATABASE:" -ForegroundColor Yellow
if (Test-Path backend\shipping.db) {
    $size = (Get-Item backend\shipping.db).Length
    Write-Host "   ✅ Database file exists ($([math]::Round($size/1KB))KB)"
} else {
    Write-Host "   ⚠️  Database not created yet (will be created on first run)"
}
Write-Host ""

# Check 6: Configuration
Write-Host "6️⃣  CONFIGURATION:" -ForegroundColor Yellow
if (Test-Path backend\.env) {
    $env_file = Get-Content backend\.env
    if ($env_file | Select-String "REDIS_URL") {
        Write-Host "   ✅ REDIS_URL configured"
    }
    if ($env_file | Select-String "SMTP_USER") {
        Write-Host "   ✅ SMTP configuration present"
    } else {
        Write-Host "   ❌ SMTP configuration missing"
    }
} else {
    Write-Host "   ❌ .env file missing"
}
Write-Host ""

Write-Host "═══════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host "Verification Complete!" -ForegroundColor Green
Write-Host ""
Write-Host "Next Steps:" -ForegroundColor Yellow
Write-Host "1. Update SMTP_PASSWORD in backend\.env"
Write-Host "2. Restart Backend: Restart-Service TrackPortBackend -Force"
Write-Host "3. Create test shipment with customer email"
Write-Host "4. Trigger notification test"
Write-Host "5. Check email inbox for notification"
Write-Host ""
```

---

## ✅ Step 9: Test Notification (After Gmail Setup)

```powershell
# 1. Create a test shipment Via API or UI
# Shipment ID: TEST-001
# Customer Email: your-test-email@gmail.com
# Status: picked_up
# Latitude: 40.7128
# Longitude: -74.0060

# 2. Go to http://localhost:8000/docs
# 3. Find: POST /notifications/test/{shipment_id}
# 4. Enter shipment_id: TEST-001
# 5. Click Execute

# 6. Check email inbox (and Spam folder)
# You should get notification with status update

Write-Host "📧 Checking if email was sent..." -ForegroundColor Yellow
Write-Host ""
Write-Host "Steps:"
Write-Host "1. Go to backend/.env and set SMTP_PASSWORD with real Gmail app password"
Write-Host "2. Restart service: Restart-Service TrackPortBackend -Force"
Write-Host "3. Create shipment with customer_email field filled"
Write-Host "4. Go to http://localhost:8000/docs"
Write-Host "5. Test POST /notifications/test/{shipment_id}"
Write-Host "6. Check email inbox (Gmail may put first mail in Spam)"
Write-Host ""
```

---

## ✅ Step 10: All Ready! Access Points

```powershell
# Frontend Dashboard
Start-Process "http://localhost:5173"

# Backend API Documentation
Start-Process "http://localhost:8000/docs"

# Check services one more time
Get-Service redis, TrackPortBackend, TrackPortCelery | Select Name, Status, StartType
```

---

## 🚨 If Something Fails

### Services not running?

```powershell
# Restart all
Stop-Service TrackPortBackend, TrackPortCelery, redis -Force
Start-Sleep -Seconds 3
Start-Service redis
Start-Sleep -Seconds 2
Start-Service TrackPortBackend
Start-Sleep -Seconds 2
Start-Service TrackPortCelery

# Check
Get-Service redis, TrackPortBackend, TrackPortCelery
```

### Backend API won't respond?

```powershell
# Check logs
Get-Content logs\backend.log | Select-String "ERROR|Exception" -A 3

# Manual test
cd backend
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
# (Press Ctrl+C to stop)

# Then restart service
Restart-Service TrackPortBackend -Force
```

### Celery not working?

```powershell
# Check logs
Get-Content logs\celery.log | Select-String "ERROR|Exception" -A 3

# Restart
Restart-Service TrackPortCelery -Force

# Check again
Start-Sleep -Seconds 3
Get-Service TrackPortCelery
```

### Redis not responding?

```powershell
# Check service
Get-Service redis

# Test connection
redis-cli ping

# Restart
Restart-Service redis -Force
redis-cli ping  # Should return PONG
```

---

## ✅ After This Checklist

Once all checks pass:

1. ✅ Services installed and running
2. ✅ Redis connected
3. ✅ Backend API operational
4. ✅ Logs writing correctly
5. ✅ Gmail app password configured
6. ✅ Email notifications working
7. ✅ System ready for production

Your TrackPort system is **fully operational** and will continue running 24/7!

---

## 📞 Need Help?

Check these files:
- **POST_INSTALLATION_GUIDE.md** - Step-by-step after setup
- **TROUBLESHOOTING.md** - Common issues and solutions
- **SERVICE_COMMANDS.md** - All service management commands
- **logs/backend.log** - Backend error details
- **logs/celery.log** - Celery worker error details
