# Verify All Services Are Running Correctly
# Usage: .\verify_services.ps1

Write-Host "🔍 Verifying TrackPort Notification System..." -ForegroundColor Cyan
Write-Host "================================================" -ForegroundColor Cyan
Write-Host ""

$allGood = $true

# 1. Check Redis
Write-Host "1️⃣  Checking Redis..." -ForegroundColor Yellow
try {
    $ping = redis-cli ping
    if ($ping -eq "PONG") {
        Write-Host "   ✅ Redis is running and responsive" -ForegroundColor Green
    } else {
        Write-Host "   ⚠️  Redis returned unexpected response: $ping" -ForegroundColor Yellow
        $allGood = $false
    }
} catch {
    Write-Host "   ❌ Redis not running or not installed" -ForegroundColor Red
    Write-Host "      Install from: https://github.com/microsoftarchive/redis/releases" -ForegroundColor Cyan
    $allGood = $false
}

# 2. Check Backend API
Write-Host ""
Write-Host "2️⃣  Checking Backend API (Port 8000)..." -ForegroundColor Yellow
try {
    $response = Invoke-WebRequest http://localhost:8000/docs -UseBasicParsing -TimeoutSec 3
    if ($response.StatusCode -eq 200) {
        Write-Host "   ✅ Backend API is running" -ForegroundColor Green
        Write-Host "      Docs: http://localhost:8000/docs" -ForegroundColor Cyan
    } else {
        Write-Host "   ⚠️  Backend API responded with status: $($response.StatusCode)" -ForegroundColor Yellow
        $allGood = $false
    }
} catch {
    Write-Host "   ❌ Backend API not accessible (http://localhost:8000)" -ForegroundColor Red
    Write-Host "      Run: .\start_backend.ps1" -ForegroundColor Cyan
    $allGood = $false
}

# 3. Check Frontend
Write-Host ""
Write-Host "3️⃣  Checking Frontend (Port 5173)..." -ForegroundColor Yellow
try {
    $response = Invoke-WebRequest http://localhost:5173 -UseBasicParsing -TimeoutSec 3
    if ($response.StatusCode -eq 200) {
        Write-Host "   ✅ Frontend is running" -ForegroundColor Green
        Write-Host "      URL: http://localhost:5173" -ForegroundColor Cyan
    } else {
        Write-Host "   ⚠️  Frontend responded with status: $($response.StatusCode)" -ForegroundColor Yellow
        $allGood = $false
    }
} catch {
    Write-Host "   ❌ Frontend not accessible (http://localhost:5173)" -ForegroundColor Red
    Write-Host "      Run: .\start_frontend.ps1" -ForegroundColor Cyan
    $allGood = $false
}

# 4. Check Celery Worker
Write-Host ""
Write-Host "4️⃣  Checking Celery Worker..." -ForegroundColor Yellow
$celeryProcess = Get-Process celery -ErrorAction SilentlyContinue
if ($celeryProcess) {
    Write-Host "   ✅ Celery Worker is running (PID: $($celeryProcess.Id))" -ForegroundColor Green
} else {
    Write-Host "   ❌ Celery Worker is not running" -ForegroundColor Red
    Write-Host "      Run: .\start_celery.ps1" -ForegroundColor Cyan
    $allGood = $false
}

# 5. Check Python Environment
Write-Host ""
Write-Host "5️⃣  Checking Python Environment..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    if ($pythonVersion -match "Python 3") {
        Write-Host "   ✅ Python is installed: $pythonVersion" -ForegroundColor Green
    } else {
        Write-Host "   ⚠️  Unexpected Python version: $pythonVersion" -ForegroundColor Yellow
        $allGood = $false
    }
} catch {
    Write-Host "   ❌ Python not found or not in PATH" -ForegroundColor Red
    Write-Host "      Download: https://www.python.org/downloads/" -ForegroundColor Cyan
    $allGood = $false
}

# 6. Check Node.js Environment
Write-Host ""
Write-Host "6️⃣  Checking Node.js Environment..." -ForegroundColor Yellow
try {
    $nodeVersion = node --version 2>&1
    if ($nodeVersion) {
        Write-Host "   ✅ Node.js is installed: $nodeVersion" -ForegroundColor Green
    }
} catch {
    Write-Host "   ❌ Node.js not found or not in PATH" -ForegroundColor Red
    Write-Host "      Download: https://nodejs.org/" -ForegroundColor Cyan
    $allGood = $false
}

# 7. Check Required Python Packages
Write-Host ""
Write-Host "7️⃣  Checking Python Packages..." -ForegroundColor Yellow
$packages = @("fastapi", "celery", "redis", "sqlalchemy")
$missingPackages = @()

foreach ($package in $packages) {
    try {
        python -c "import $package" 2>&1 | Out-Null
        Write-Host "   ✅ $package is installed" -ForegroundColor Green
    } catch {
        Write-Host "   ❌ $package is NOT installed" -ForegroundColor Red
        $missingPackages += $package
        $allGood = $false
    }
}

if ($missingPackages.Count -gt 0) {
    Write-Host ""
    Write-Host "   Install missing packages:" -ForegroundColor Yellow
    Write-Host "   cd backend" -ForegroundColor Cyan
    Write-Host "   pip install $($missingPackages -join ' ')" -ForegroundColor Cyan
}

# 8. Check .env file
Write-Host ""
Write-Host "8️⃣  Checking Configuration Files..." -ForegroundColor Yellow
if (Test-Path "backend\.env") {
    Write-Host "   ✅ backend/.env exists" -ForegroundColor Green
    $envContent = Get-Content "backend\.env"
    
    if ($envContent -match "SMTP_PASSWORD=xxxx") {
        Write-Host "   ⚠️  SMTP_PASSWORD not configured (still has placeholder)" -ForegroundColor Yellow
        Write-Host "      Set Gmail App Password in backend/.env" -ForegroundColor Cyan
        $allGood = $false
    } elseif ($envContent -match "SMTP_PASSWORD=") {
        Write-Host "   ✅ SMTP_PASSWORD is configured" -ForegroundColor Green
    }
    
    if ($envContent -match "REDIS_URL") {
        Write-Host "   ✅ REDIS_URL is configured" -ForegroundColor Green
    }
} else {
    Write-Host "   ❌ backend/.env not found" -ForegroundColor Red
    $allGood = $false
}

# Final Summary
Write-Host ""
Write-Host "================================================" -ForegroundColor Cyan

if ($allGood) {
    Write-Host "✅ ALL SYSTEMS READY!" -ForegroundColor Green
    Write-Host ""
    Write-Host "Access the system at:" -ForegroundColor Cyan
    Write-Host "  • Frontend: http://localhost:5173" -ForegroundColor White
    Write-Host "  • API Docs: http://localhost:8000/docs" -ForegroundColor White
    Write-Host "  • Redis: localhost:6379" -ForegroundColor White
} else {
    Write-Host "⚠️  SOME ISSUES FOUND - Please fix above errors" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Quick fixes:" -ForegroundColor Cyan
    Write-Host "  1. Start Redis: redis-server" -ForegroundColor White
    Write-Host "  2. Start Backend: .\start_backend.ps1" -ForegroundColor White
    Write-Host "  3. Start Celery: .\start_celery.ps1" -ForegroundColor White
    Write-Host "  4. Start Frontend: .\start_frontend.ps1" -ForegroundColor White
    Write-Host ""
    Write-Host "Or use: .\start_all_services.ps1" -ForegroundColor White
}

Write-Host ""
Write-Host "For detailed setup: see SETUP_GUIDE.md" -ForegroundColor Cyan
Write-Host "================================================" -ForegroundColor Cyan
