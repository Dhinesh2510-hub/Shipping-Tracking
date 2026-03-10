# 🚀 Complete Notification System Setup Guide

## Prerequisites
- Python 3.9+
- Node.js 16+
- Redis (Windows version)
- Git

---

## ⚙️ Step 1: Install Redis (One-time)

### Option A: Redis for Windows (Recommended)
1. Download: [GitHub Releases - Redis Windows](https://github.com/microsoftarchive/redis/releases)
2. Download `Redis-x64-X.X.X.msi`
3. Run installer with default settings
4. Redis will auto-start as a Windows Service

**Verify Redis is running:**
```powershell
redis-cli ping
# Should return: PONG
```

### Option B: Windows Subsystem for Linux (WSL2)
```bash
# Inside WSL2
sudo apt-get install redis-server
redis-server
```

---

## 🔐 Step 2: Gmail SMTP Setup (One-time)

### Get Gmail App Password:
1. Go to: https://myaccount.google.com/apppasswords
2. Select **Mail** and **Windows Computer**
3. Google generates a 16-character password
4. Copy and paste into `.env` file:

```
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=xxxx xxxx xxxx xxxx
```

**OR use any other SMTP provider:**
- Microsoft Outlook: `smtp.office365.com` (Port 587)
- SendGrid: `smtp.sendgrid.net` (Port 587)
- Custom SMTP server

---

## 🐍 Step 3: Backend Setup

### Install Dependencies:
```powershell
cd backend
pip install -r requirements.txt
```

### Verify Database:
```powershell
# Optional: Reset database for fresh start
rm shipping.db
python -c "from app.database import Base, engine; Base.metadata.create_all(engine); print('✅ Database ready')"
```

---

## 🏃 Step 4: Start All Services

### Option A: Manual Start (4 Terminal Windows)

**Terminal 1 - Backend API:**
```powershell
cd backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2 - Celery Worker (Processes Notifications):**
```powershell
cd backend
celery -A app.tasks.celery_app worker --loglevel=info
```

**Terminal 3 - Redis (if not running as service):**
```powershell
redis-server
```

**Terminal 4 - Frontend:**
```powershell
cd frontend
npm install  # (if not done)
npm run dev
```

---

### Option B: Automated Start (Recommended - Windows)

**Run this PowerShell script:**

```powershell
# Save as: start_all_services.ps1
# Right-click → Run with PowerShell

# Check if Redis is running
Write-Host "Checking Redis..." -ForegroundColor Cyan
$redisRunning = $null -ne (Get-Process redis-server -ErrorAction SilentlyContinue)

if (-not $redisRunning) {
    Write-Host "⚠️  Redis not running. Starting..." -ForegroundColor Yellow
    Start-Service redis -ErrorAction SilentlyContinue
}

# Start Backend
Write-Host "Starting Backend API..." -ForegroundColor Green
Start-Process powershell -ArgumentList "cd backend; python -m uvicorn app.main:app --reload"
Start-Sleep -Seconds 2

# Start Celery Worker
Write-Host "Starting Celery Worker..." -ForegroundColor Green
Start-Process powershell -ArgumentList "cd backend; celery -A app.tasks.celery_app worker --loglevel=info"
Start-Sleep -Seconds 2

# Start Frontend
Write-Host "Starting Frontend..." -ForegroundColor Green
Start-Process powershell -ArgumentList "cd frontend; npm run dev"

Write-Host "✅ All services started!" -ForegroundColor Green
Write-Host "📱 Frontend: http://localhost:5173" -ForegroundColor Cyan
Write-Host "🔌 API: http://localhost:8000" -ForegroundColor Cyan
Write-Host "📚 Docs: http://localhost:8000/docs" -ForegroundColor Cyan
```

---

## 📝 Step 5: Verify Everything Works

### 1. Check Services Running:
```powershell
# Check Backend
Invoke-WebRequest http://localhost:8000/docs
# Should open API docs

# Check Frontend
Invoke-WebRequest http://localhost:5173
# Should return HTML

# Check Redis
redis-cli ping
# Should return: PONG

# Check Celery
# Look for: "celery@COMPUTERNAME ready. pid=..."
```

### 2. Test Notification System:

**Create a test shipment:**
```bash
curl -X POST http://localhost:8000/api/v1/shipments/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "tracking_number": "TRK-TEST-001",
    "provider_code": "FEDEX",
    "product_id": "PROD-001",
    "origin": "Chennai, TN",
    "destination": "Mumbai, IN",
    "customer_email": "test@example.com",
    "customer_phone": "+91-9876543210",
    "ordered_at": "2026-03-01T10:00:00Z",
    "estimated_delivery": "2026-03-05T18:00:00Z"
  }'
```

**Trigger Test Notification:**
```bash
POST http://localhost:8000/api/v1/notifications/test/{shipment_id}
```

**Check Console Output:**
- Terminal 2 (Celery): Should show task executed
- Terminal 1 (Backend): Should show notification sent
- Check email for actual email notification

---

## 🧪 Expected Output

### Celery Worker (Terminal 2):
```
celery@DESKTOP-ABC worker ready.
[tasks]
  . app.tasks.notification_tasks.send_shipment_notification
  . app.tasks.shipment_tasks.poll_all_shipments
  . app.tasks.shipment_tasks.update_shipment_telemetry

[2026-03-02 10:30:45,123: INFO/MainProcess] Connected to redis://localhost:6379/0
[2026-03-02 10:30:50,456: INFO/MainProcess] Task send_shipment_notification[abc-def-ghi] received
[2026-03-02 10:30:51,789: INFO/MainProcess] ✅ Email sent successfully to test@example.com
```

### Backend Notification:
```
✅ Email sent successfully to test@example.com
🔔 PUSH NOTIFICATION SENT
To User: user-uuid
Title: 📦 Shipment Update: TRK-TEST-001
📦 WHATSAPP NOTIFICATION ENGINE
To: +91-9876543210
```

---

## 🐛 Troubleshooting

### Redis Connection Error
```
ConnectionError: Cannot connect to redis://localhost:6379/0
```
**Fix:**
```powershell
# Check if Redis is running
Get-Service redis

# Start if not running
Start-Service redis

# Or install: https://github.com/microsoftarchive/redis/releases
```

### Celery Task Not Processing
```
celery@... ready.
[tasks] (empty list)
```
**Fix:**
```powershell
# Kill and restart Celery
Get-Process celery | Stop-Process
cd backend
celery -A app.tasks.celery_app worker --loglevel=debug
```

### SMTP Connection Error
```
ERROR: SMTPAuthenticationError: (535, b'5.7.8 Username and password not accepted')
```
**Fix:**
1. Verify App Password is correct (NOT your Google password)
2. Regenerate at: https://myaccount.google.com/apppasswords
3. Update `.env` file
4. Restart backend

### Port Already in Use
```
Address already in use ('0.0.0.0', 8000)
```
**Fix:**
```powershell
# Find process using port 8000
Get-NetTCPConnection -LocalPort 8000

# Kill it
Stop-Process -Id <PID> -Force

# Or use different port
uvicorn app.main:app --port 8001
```

---

## 📊 Notification Flow

```
Customer receives shipment
    ↓
Shipment status changes (picked_up, in_transit, etc.)
    ↓
Backend API triggers: send_shipment_notification.delay(shipment_id)
    ↓
Celery worker picks up task from Redis
    ↓
Notification service builds message with:
  • Current location (nearest city)
  • Time remaining
  • Progress percentage
  • Status-specific emoji & message
    ↓
Sends via:
  ├─ Email (HTML template)
  ├─ Push notification (In-app)
  └─ WhatsApp (if phone available)
    ↓
Customer gets notification!
```

---

## 🔗 Useful URLs

- **API Docs:** http://localhost:8000/docs
- **API ReDoc:** http://localhost:8000/redoc
- **Frontend:** http://localhost:5173
- **Redis CLI:** `redis-cli`

---

## 📧 What Notifications Include

### Email Format:
```
FROM: your-email@gmail.com
TO: customer@example.com
SUBJECT: 📦 Shipment Update: TRK-NYC-1234

HTML Template containing:
- Current location (nearest city)
- Time remaining to delivery
- Origin & Destination
- Progress bar (in transit)
- Live tracking link
```

### In-App Notifications:
```
Title: 📦 Shipment Update: TRK-NYC-1234
Message: "Your shipment is in transit at Salem, TN. Estimated delivery: 1 day left"
Timestamp: Auto-recorded
```

---

## ✅ Checklist

- [ ] Redis installed and running
- [ ] Gmail App Password generated and in `.env`
- [ ] Backend dependencies installed (`pip install -r requirements.txt`)
- [ ] Frontend dependencies installed (`npm install`)
- [ ] All 4 services started (API, Celery, Redis, Frontend)
- [ ] Can access http://localhost:5173
- [ ] Can access http://localhost:8000/docs
- [ ] Test notification sent successfully
- [ ] Email received in inbox

---

**Ready to go! Your notification system is now fully operational.** 🚀
