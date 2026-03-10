# Start All Services for Notification System
# Usage: Right-click → Run with PowerShell

Write-Host "🚀 Starting TrackPort Notification System..." -ForegroundColor Cyan
Write-Host "=================================================" -ForegroundColor Cyan

# Check if running from correct directory
if (-not (Test-Path "backend")) {
    Write-Host "❌ Error: Run this script from the root directory (where backend/ folder is)" -ForegroundColor Red
    exit
}

# Function to check if a service/process is running
function Test-ServiceRunning($name) {
    $null -ne (Get-Process $name -ErrorAction SilentlyContinue)
}

# 1. Check and Start Redis
Write-Host ""
Write-Host "1️⃣  Checking Redis Server..." -ForegroundColor Yellow

$redisRunning = Test-ServiceRunning "redis-server"
if ($redisRunning) {
    Write-Host "✅ Redis is running" -ForegroundColor Green
} else {
    Write-Host "⚠️  Redis not running. Attempting to start..." -ForegroundColor Yellow
    
    # Try to start Redis service
    $redisService = Get-Service -Name redis -ErrorAction SilentlyContinue
    if ($redisService) {
        Start-Service redis -ErrorAction SilentlyContinue
        Start-Sleep -Seconds 1
        if ((Get-Service redis).Status -eq 'Running') {
            Write-Host "✅ Redis service started" -ForegroundColor Green
        }
    } else {
        Write-Host "⚠️  Redis service not found. Make sure Redis is installed:" -ForegroundColor Yellow
        Write-Host "   Download: https://github.com/microsoftarchive/redis/releases" -ForegroundColor Cyan
        Write-Host "   Or run: redis-server.exe manually" -ForegroundColor Cyan
    }
}

# 2. Start Backend API
Write-Host ""
Write-Host "2️⃣  Starting Backend API (Port 8000)..." -ForegroundColor Yellow

$backendProcess = Start-Process powershell -ArgumentList `
    "cd '$(Get-Location)\backend'; python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000" `
    -PassThru

Write-Host "✅ Backend API started (PID: $($backendProcess.Id))" -ForegroundColor Green
Start-Sleep -Seconds 3

# 3. Start Celery Worker
Write-Host ""
Write-Host "3️⃣  Starting Celery Worker (Notification Processor)..." -ForegroundColor Yellow

$celeryProcess = Start-Process powershell -ArgumentList `
    "cd '$(Get-Location)\backend'; celery -A app.tasks.celery_app worker --loglevel=info" `
    -PassThru

Write-Host "✅ Celery Worker started (PID: $($celeryProcess.Id))" -ForegroundColor Green
Start-Sleep -Seconds 2

# 4. Start Frontend
Write-Host ""
Write-Host "4️⃣  Starting Frontend (Port 5173)..." -ForegroundColor Yellow

$frontendProcess = Start-Process powershell -ArgumentList `
    "cd '$(Get-Location)\frontend'; npm run dev" `
    -PassThru

Write-Host "✅ Frontend started (PID: $($frontendProcess.Id))" -ForegroundColor Green

# Summary
Write-Host ""
Write-Host "=================================================" -ForegroundColor Green
Write-Host "✅ ALL SERVICES STARTED SUCCESSFULLY!" -ForegroundColor Green
Write-Host "=================================================" -ForegroundColor Green
Write-Host ""
Write-Host "📱 Frontend:" -ForegroundColor Cyan
Write-Host "   http://localhost:5173" -ForegroundColor White
Write-Host ""
Write-Host "🔌 API:" -ForegroundColor Cyan
Write-Host "   http://localhost:8000" -ForegroundColor White
Write-Host "   Docs: http://localhost:8000/docs" -ForegroundColor White
Write-Host ""
Write-Host "📋 Processes Started:" -ForegroundColor Cyan
Write-Host "   Backend API (Python Uvicorn): PID $($backendProcess.Id)" -ForegroundColor White
Write-Host "   Celery Worker: PID $($celeryProcess.Id)" -ForegroundColor White
Write-Host "   Frontend (Vite): PID $($frontendProcess.Id)" -ForegroundColor White
Write-Host ""
Write-Host "⚠️  To stop all services, press Ctrl+C or kill the processes above" -ForegroundColor Yellow
Write-Host ""
Write-Host "For troubleshooting, see: SETUP_GUIDE.md" -ForegroundColor Cyan
Write-Host ""

# Wait for user input to keep script running
Write-Host "Press any key to continue monitoring..." -ForegroundColor Yellow
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
