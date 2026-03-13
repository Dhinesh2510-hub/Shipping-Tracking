# TrackPort v2.0 Unified Launcher (Stable Hybrid Edition)
Write-Host "[LOGS] Initializing TrackPort Stable Environment..." -ForegroundColor Cyan

# 1. Ensure Redis is running (Infrastructure)
Write-Host "[INFRA] Starting Redis backing service..." -ForegroundColor Yellow
& docker-compose up -d redis

if ($LASTEXITCODE -ne 0) {
    Write-Host "[ERROR] Docker/Redis failed to start. Please ensure Docker Desktop is running." -ForegroundColor Red
    return
}

# 2. Cleanup orphan processes
Write-Host "[CLEAN] Clearing old session processes..." -ForegroundColor Gray
taskkill /F /IM python.exe /T 2>$null
taskkill /F /IM uvicorn.exe /T 2>$null

# 3. Start Backend (Local for Supabase stability)
Write-Host "[BACKEND] Launching API Hub (Port 8000)..." -ForegroundColor Green
cd backend
$BackendCmd = "..\.venv\Scripts\python.exe -m uvicorn app.main:app --host 0.0.0.0 --port 8000"
Start-Process powershell -ArgumentList "-NoExit", "-Command", "Write-Host '--- TRACKPORT BACKEND ---' -ForegroundColor Green; $BackendCmd"
cd ..

# 4. Start Frontend
Write-Host "[FRONTEND] Launching Dashboard (Port 5173)..." -ForegroundColor Magenta
cd frontend
$FrontendCmd = "npm run dev -- --host"
Start-Process powershell -ArgumentList "-NoExit", "-Command", "Write-Host '--- TRACKPORT FRONTEND ---' -ForegroundColor Magenta; $FrontendCmd"
cd ..

Write-Host ""
Write-Host "🚀 ALL SYSTEMS ONLINE" -ForegroundColor Green
Write-Host "----------------------------------------"
Write-Host "API:      http://localhost:8000/api/v1" -ForegroundColor Gray
Write-Host "DASHBOARD: http://localhost:5173" -ForegroundColor Cyan
Write-Host "----------------------------------------"
Write-Host "Note: Keep the backend and frontend terminal windows open." -ForegroundColor Yellow
