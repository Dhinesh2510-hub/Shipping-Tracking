# Quick Start Guide for Notification System

## 🚀 Quick Start (Choose ONE Option)

### Option 1: Automated Start (Recommended) ⭐
```powershell
# Right-click → Run with PowerShell
.\start_all_services.ps1
```
**Starts all 4 services in separate windows:**
- Backend API
- Celery Worker
- Frontend
- Monitors Redis

---

### Option 2: Manual Start (4 Terminal Windows)

**Terminal 1 - Backend API:**
```powershell
.\start_backend.ps1
```

**Terminal 2 - Celery Worker:**
```powershell
.\start_celery.ps1
```

**Terminal 3 - Frontend:**
```powershell
.\start_frontend.ps1
```

**Terminal 4 - Redis (if not running as service):**
```powershell
redis-server
# Or if Redis is a Windows Service:
# Get-Service redis | Start-Service
```

---

## ✅ Verify All Services

### Check Backend API:
```powershell
Invoke-WebRequest http://localhost:8000/docs -UseBasicParsing
# Should open API documentation
```

### Check Frontend:
```powershell
Invoke-WebRequest http://localhost:5173 -UseBasicParsing
# Should return HTML content
```

### Check Redis:
```powershell
redis-cli ping
# Should return: PONG
```

### Check Celery Worker:
Look in the Celery terminal, you should see:
```
celery@YOURCOMPUTER ready. pid=12345
[tasks]
  . app.tasks.notification_tasks.send_shipment_notification
  . app.tasks.shipment_tasks.poll_all_shipments
```

---

## 📊 URLs to Access

| Service | URL | Purpose |
|---------|-----|---------|
| Frontend | http://localhost:5173 | Dashboard, tracking, notifications |
| API Docs | http://localhost:8000/docs | Swagger documentation |
| API ReDoc | http://localhost:8000/redoc | Alternative API docs |
| Redis | localhost:6379 | Task queue (no web interface) |

---

## 🧪 Test Notification System

### 1. Create Test Shipment:
```powershell
$headers = @{
    "Content-Type" = "application/json"
    "Authorization" = "Bearer YOUR_JWT_TOKEN"
}

$body = @{
    tracking_number = "TRK-TEST-$(Get-Random)"
    provider_code = "FEDEX"
    product_id = "PROD-001"
    origin = "Chennai, TN"
    destination = "Mumbai, IN"
    customer_email = "test@gmail.com"
    customer_phone = "+91-9876543210"
    ordered_at = (Get-Date).ToUniversalTime().ToString("o")
    estimated_delivery = (Get-Date).AddDays(3).ToUniversalTime().ToString("o")
} | ConvertTo-Json

Invoke-WebRequest -Uri http://localhost:8000/api/v1/shipments/ `
    -Method POST `
    -Headers $headers `
    -Body $body
```

### 2. Trigger Test Notification:
```powershell
# Replace SHIPMENT_ID with actual ID
Invoke-WebRequest -Uri http://localhost:8000/api/v1/notifications/test/SHIPMENT_ID `
    -Method POST `
    -Headers @{"Authorization" = "Bearer YOUR_JWT_TOKEN"}
```

### 3. Check Email:
```
From: your-email@gmail.com (configured in .env)
To: test@gmail.com
Subject: 📦 Shipment Update: TRK-TEST-XXXXX
```

---

## 📋 Expected Console Output

### Backend API Terminal:
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Application startup complete
```

### Celery Worker Terminal:
```
celery@DESKTOP-ABC ready.
[2026-03-02 10:30:45,123: INFO/MainProcess] Connected to redis://localhost:6379/0
[2026-03-02 10:30:51,789: INFO/MainProcess] Task send_shipment_notification[task-id] received
[2026-03-02 10:30:52,456: INFO/MainProcess] ✅ Email sent successfully to test@gmail.com
```

### Frontend Terminal:
```
  ➜  Local:   http://localhost:5173/
  ➜  press h to show help
```

---

## 🔧 Configuration

All settings are in: `backend/.env`

### Email Notifications:
```ini
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=xxxx xxxx xxxx xxxx  # Gmail App Password
```

**Get Gmail App Password:**
1. Enable 2FA on https://myaccount.google.com
2. Go to https://myaccount.google.com/apppasswords
3. Select "Mail" and "Windows Computer"
4. Copy 16-char password
5. Add to `.env` file

### Redis Connection:
```ini
REDIS_URL=redis://localhost:6379/0
```

---

## 🐛 Quick Troubleshooting

### "Cannot connect to redis://localhost:6379/0"
```powershell
# Check if Redis is running
Get-Process redis-server

# If not found, install from:
# https://github.com/microsoftarchive/redis/releases

# Or start manually:
redis-server
```

### "SMTPAuthenticationError"
```
✓ Verify Gmail App Password is correct (NOT your Gmail password)
✓ Regenerate at: https://myaccount.google.com/apppasswords
✓ Update .env file
✓ Restart backend
```

### "Port already in use"
```powershell
# Find process using port 8000
Get-NetTCPConnection -LocalPort 8000

# Kill it
Stop-Process -Id <PID> -Force
```

### Celery shows no tasks
```
✓ Kill and restart Celery:
  Get-Process celery | Stop-Process -Force
  
✓ Run with debug logging:
  celery -A app.tasks.celery_app worker --loglevel=debug
```

---

## 📧 What Happens When Shipment Status Changes

1. **Backend receives status update**
   ```
   PUT /api/v1/shipments/{id} → status: "in_transit"
   ```

2. **Celery task is queued**
   ```
   send_shipment_notification.delay(shipment_id)
   ```

3. **Celery worker processes**
   ```
   • Calculates nearest city
   • Calculates time remaining
   • Builds email message
   • Sends email
   • Saves in-app notification
   ```

4. **Customer receives notifications**
   ```
   Email: Professional HTML template
   In-App: Notification in Notifications page
   WhatsApp: If phone number available
   ```

---

## 🔗 Useful Commands

```powershell
# Check service status
Get-Process redis-server, celery, node, python

# Stop all processes
Get-Process redis-server, celery, node, python | Stop-Process

# View Redis info
redis-cli INFO

# Clear Redis cache (⚠️ removes all queued tasks)
redis-cli FLUSHDB

# Check pending Celery tasks
redis-cli KEYS "*celery*"
```

---

## ✅ Checklist Before Going Live

- [ ] Redis is running
- [ ] Backend API starts without errors
- [ ] Celery worker connects to Redis
- [ ] Frontend loads at http://localhost:5173
- [ ] Gmail App Password is set in `.env`
- [ ] Can create a shipment via API
- [ ] Test notification is sent successfully
- [ ] Email is received in inbox
- [ ] In-app notification appears

---

**🎉 You're all set! The notification system is ready to use.**

For detailed setup instructions, see: `SETUP_GUIDE.md`
