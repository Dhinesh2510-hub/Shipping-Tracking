# Service Management Quick Reference
# Run these commands from PowerShell (Admin)

# ══════════════════════════════════════════════════════════════
# QUICK REFERENCE
# ══════════════════════════════════════════════════════════════

# Check all services status:
Get-Service redis, TrackPortBackend, TrackPortCelery | Select Name, Status, StartType

# Start all services:
Start-Service redis, TrackPortBackend, TrackPortCelery

# Stop all services:
Stop-Service redis, TrackPortBackend, TrackPortCelery -Force

# Restart all services:
Restart-Service redis, TrackPortBackend, TrackPortCelery

# View Backend API logs (last 100 lines):
Get-Content logs\backend.log -Tail 100

# View Celery Worker logs (last 100 lines):
Get-Content logs\celery.log -Tail 100

# Test Backend API:
Invoke-WebRequest http://localhost:8000/docs -UseBasicParsing

# Test Frontend:
Invoke-WebRequest http://localhost:5173 -UseBasicParsing

# ══════════════════════════════════════════════════════════════
# INDIVIDUAL SERVICE COMMANDS
# ══════════════════════════════════════════════════════════════

# REDIS SERVICE
# ─────────────────────────────────────────────────────────────
Get-Service redis                      # Check status
Start-Service redis                    # Start
Stop-Service redis -Force              # Stop
redis-cli ping                         # Test connectivity (should return PONG)

# BACKEND API SERVICE (TrackPortBackend)
# ─────────────────────────────────────────────────────────────
Get-Service TrackPortBackend           # Check status
Start-Service TrackPortBackend         # Start
Stop-Service TrackPortBackend -Force   # Stop
Get-Content logs\backend.log           # View logs

# Test Backend API:
curl http://localhost:8000/api/v1/status

# CELERY WORKER SERVICE (TrackPortCelery)
# ─────────────────────────────────────────────────────────────
Get-Service TrackPortCelery            # Check status
Start-Service TrackPortCelery          # Start
Stop-Service TrackPortCelery -Force    # Stop
Get-Content logs\celery.log            # View logs

# ══════════════════════════════════════════════════════════════
# TROUBLESHOOTING
# ══════════════════════════════════════════════════════════════

# Service won't start?
# 1. Check logs for errors
Get-Content logs\backend.log

# 2. Test manual run
cd backend
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000

# 3. Check if port 8000 is already in use
netstat -ano | findstr :8000

# Redis not responding?
# 1. Check if service is running
Get-Service redis

# 2. Test connection
redis-cli ping

# 3. Restart Redis
Restart-Service redis -Force

# Celery not processing tasks?
# 1. Check Celery logs
Get-Content logs\celery.log

# 2. Restart Celery
Restart-Service TrackPortCelery -Force

# ══════════════════════════════════════════════════════════════
# MONITORING
# ══════════════════════════════════════════════════════════════

# Real-time service monitoring:
Get-Service redis, TrackPortBackend, TrackPortCelery -OutVariable services
$services | Format-Table -AutoSize

# Live log monitoring (Ctrl+C to stop):
Get-Content logs\backend.log -Wait -Tail 50

# Check service startup type:
Get-Service TrackPortBackend, TrackPortCelery | Select Name, StartType

# Change startup type to automatic:
Set-Service TrackPortBackend -StartupType Automatic
Set-Service TrackPortCelery -StartupType Automatic

# ══════════════════════════════════════════════════════════════
# TESTING SYSTEM
# ══════════════════════════════════════════════════════════════

# Test all components:
Write-Host "Testing Redis..." -ForegroundColor Yellow
redis-cli ping
Write-Host ""

Write-Host "Testing Backend API..." -ForegroundColor Yellow
curl http://localhost:8000/docs
Write-Host ""

Write-Host "Testing Frontend..." -ForegroundColor Yellow
curl http://localhost:5173
Write-Host ""

# Run full system check:
# Backend status
$backend = Get-Service TrackPortBackend
Write-Host "Backend: $($backend.Status)" -ForegroundColor $(if($backend.Status -eq "Running"){"Green"}else{"Red"})

# Celery status
$celery = Get-Service TrackPortCelery
Write-Host "Celery: $($celery.Status)" -ForegroundColor $(if($celery.Status -eq "Running"){"Green"}else{"Red"})

# Redis status
$redis = Get-Service redis
Write-Host "Redis: $($redis.Status)" -ForegroundColor $(if($redis.Status -eq "Running"){"Green"}else{"Red"})

# ══════════════════════════════════════════════════════════════
# UNINSTALL SERVICES (if needed)
# ══════════════════════════════════════════════════════════════

# Stop services first
Stop-Service TrackPortBackend, TrackPortCelery -Force

# Uninstall Backend service
& ".\nssm\nssm.exe" remove TrackPortBackend confirm

# Uninstall Celery service
& ".\nssm\nssm.exe" remove TrackPortCelery confirm

# ══════════════════════════════════════════════════════════════
# USEFUL LINKS
# ══════════════════════════════════════════════════════════════

# Backend API Documentation: http://localhost:8000/docs
# Frontend Dashboard: http://localhost:5173
# Redis Monitoring: redis-cli

# Backend .env location: backend\.env
# Backend logs: logs\backend.log
# Celery logs: logs\celery.log
