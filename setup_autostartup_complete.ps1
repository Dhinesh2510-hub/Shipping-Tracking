# Complete Automatic Setup - Backend + Frontend Auto-Start on System Boot
# Run as Administrator
# This ensures both backend API and frontend immediately connect after system shutdown/restart

Write-Host "=================================" -ForegroundColor Cyan
Write-Host "TrackPort - Complete Auto-Startup Setup" -ForegroundColor Cyan
Write-Host "Backend API + Frontend Dev Server" -ForegroundColor Cyan
Write-Host "=================================" -ForegroundColor Cyan
Write-Host ""

# Check if running as Administrator
$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole] "Administrator")
if (-not $isAdmin) {
    Write-Host "[ERROR] Run this script as Administrator" -ForegroundColor Red
    Write-Host ""
    Write-Host "Steps:" -ForegroundColor Yellow
    Write-Host "1. Right-click PowerShell" -ForegroundColor White
    Write-Host "2. Select 'Run as Administrator'" -ForegroundColor White
    Write-Host "3. Run this script again" -ForegroundColor White
    exit
}

Write-Host "[OK] Running as Administrator" -ForegroundColor Green
Write-Host ""

# Step 1: Check prerequisites
Write-Host "Step 1: Checking Prerequisites..." -ForegroundColor Yellow
Write-Host "=================================" -ForegroundColor Yellow
Write-Host ""

$prereqMissing = $false

# Check Python
if (python --version 2>&1 | Out-Null) {
    $pythonVersion = python --version 2>&1
    Write-Host "   [OK] Python installed: $pythonVersion" -ForegroundColor Green
} else {
    Write-Host "   [ERROR] Python is NOT installed" -ForegroundColor Red
    $prereqMissing = $true
}

# Check Node.js
if (node --version 2>&1 | Out-Null) {
    $nodeVersion = node --version 2>&1
    Write-Host "   [OK] Node.js installed: $nodeVersion" -ForegroundColor Green
} else {
    Write-Host "   [ERROR] Node.js is NOT installed" -ForegroundColor Red
    $prereqMissing = $true
}

# Check npm
if (npm --version 2>&1 | Out-Null) {
    $npmVersion = npm --version 2>&1
    Write-Host "   [OK] npm installed: $npmVersion" -ForegroundColor Green
} else {
    Write-Host "   [ERROR] npm is NOT installed" -ForegroundColor Red
    $prereqMissing = $true
}

# Check Redis
if (redis-cli ping 2>&1 | Out-Null) {
    Write-Host "   [OK] Redis is running" -ForegroundColor Green
} else {
    Write-Host "   [WARNING] Redis is NOT running" -ForegroundColor Yellow
    Write-Host "   (Optional: needed for task queue features)" -ForegroundColor Gray
}

Write-Host ""

if ($prereqMissing) {
    Write-Host "[ERROR] Missing prerequisites!" -ForegroundColor Red
    Write-Host ""
    Write-Host "Install:" -ForegroundColor Yellow
    Write-Host "   - Python 3.9+: https://www.python.org/" -ForegroundColor White
    Write-Host "   - Node.js 18+: https://nodejs.org/" -ForegroundColor White
    exit
}

# Step 2: Download NSSM if not present
Write-Host "Step 2: Checking NSSM (Service Manager)..." -ForegroundColor Yellow
Write-Host "=================================" -ForegroundColor Yellow
Write-Host ""

$nssmPath = "$PSScriptRoot\nssm"
$nssmExe = "$nssmPath\nssm.exe"

if (-not (Test-Path $nssmExe)) {
    Write-Host "Downloading NSSM..." -ForegroundColor Cyan
    
    try {
        if (-not (Test-Path $nssmPath)) {
            New-Item -ItemType Directory -Path $nssmPath -Force | Out-Null
        }
        
        $downloadUrl = "https://nssm.cc/download/nssm-2.24-101-g897c7ad.zip"
        $zipPath = "$PSScriptRoot\nssm.zip"
        
        Invoke-WebRequest -Uri $downloadUrl -OutFile $zipPath -UseBasicParsing
        Write-Host "   [OK] Downloaded" -ForegroundColor Green
        
        Write-Host "   Extracting..." -ForegroundColor Cyan
        Expand-Archive -Path $zipPath -DestinationPath "$PSScriptRoot" -Force
        
        $extractedFolder = Get-ChildItem "$PSScriptRoot\nssm*" -Directory | Select-Object -First 1
        if ($extractedFolder) {
            Copy-Item "$($extractedFolder.FullName)\win64\nssm.exe" $nssmExe -Force
            Remove-Item "$($extractedFolder.FullName)" -Recurse -Force
        }
        
        Remove-Item $zipPath -Force
        
        Write-Host "   [OK] NSSM installed" -ForegroundColor Green
    } catch {
        Write-Host "   [ERROR] Failed to download NSSM" -ForegroundColor Red
        Write-Host "   Manual download: https://nssm.cc/download" -ForegroundColor Yellow
        exit
    }
} else {
    Write-Host "[OK] NSSM already installed" -ForegroundColor Green
}

Write-Host ""

# Step 3: Create logs directory
Write-Host "Step 3: Setting up directories..." -ForegroundColor Yellow
Write-Host "=================================" -ForegroundColor Yellow
Write-Host ""

$logPath = "$PSScriptRoot\logs"
if (-not (Test-Path $logPath)) {
    New-Item -ItemType Directory -Path $logPath -Force | Out-Null
    Write-Host "   [OK] Created logs directory" -ForegroundColor Green
} else {
    Write-Host "   [OK] Logs directory exists" -ForegroundColor Green
}

Write-Host ""

# Step 4: Install Backend Service
Write-Host "Step 4: Installing Backend API Service..." -ForegroundColor Yellow
Write-Host "=================================" -ForegroundColor Yellow
Write-Host ""

& "$PSScriptRoot\install_backend_service.ps1"

Write-Host ""

# Step 5: Install Frontend Service
Write-Host "Step 5: Installing Frontend Dev Server Service..." -ForegroundColor Yellow
Write-Host "=================================" -ForegroundColor Yellow
Write-Host ""

& "$PSScriptRoot\install_frontend_service.ps1"

Write-Host ""

# Step 6: Install Celery Service (Optional - if it exists)
if (Test-Path "$PSScriptRoot\install_celery_service.ps1") {
    Write-Host "Step 6: Installing Celery Worker Service..." -ForegroundColor Yellow
    Write-Host "=================================" -ForegroundColor Yellow
    Write-Host ""
    
    & "$PSScriptRoot\install_celery_service.ps1"
    
    Write-Host ""
}

# Step 7: Verify all services
Write-Host "Step 7: Verifying All Services..." -ForegroundColor Green
Write-Host "=================================" -ForegroundColor Green
Write-Host ""

$services = @("TrackPortBackend", "TrackPortFrontend")

foreach ($svc in $services) {
    $service = Get-Service -Name $svc -ErrorAction SilentlyContinue
    if ($service) {
        $status = $service.Status
        $statusColor = if ($status -eq "Running") { "Green" } else { "Yellow" }
        $statusSymbol = if ($status -eq "Running") { "[✓]" } else { "[*]" }
        Write-Host "$statusSymbol $svc : $status" -ForegroundColor $statusColor
    } else {
        Write-Host "[✗] $svc : NOT INSTALLED" -ForegroundColor Red
    }
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "✓ AUTO-STARTUP SETUP COMPLETE" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""

Write-Host "What Happens After System Restart:" -ForegroundColor Cyan
Write-Host "   1. System boots up" -ForegroundColor White
Write-Host "   2. Backend API auto-starts on port 8000" -ForegroundColor White
Write-Host "   3. Frontend auto-starts on port 5173" -ForegroundColor White
Write-Host "   4. Frontend automatically proxies to backend" -ForegroundColor White
Write-Host "   5. You can immediately access http://localhost:5173" -ForegroundColor White
Write-Host ""

Write-Host "Services Auto-Starting:" -ForegroundColor Cyan
Write-Host "   ✓ Backend API (http://localhost:8000)" -ForegroundColor Green
Write-Host "   ✓ Frontend Dev Server (http://localhost:5173)" -ForegroundColor Green
Write-Host ""

Write-Host "Features:" -ForegroundColor Cyan
Write-Host "   • Auto-restart on failure (3-second delay)" -ForegroundColor White
Write-Host "   • Automatic recovery after system shutdown" -ForegroundColor White
Write-Host "   • No manual intervention needed" -ForegroundColor White
Write-Host "   • All connections persistent" -ForegroundColor White
Write-Host ""

Write-Host "Access Points:" -ForegroundColor Cyan
Write-Host "   Frontend: http://localhost:5173" -ForegroundColor White
Write-Host "   API Docs: http://localhost:8000/docs" -ForegroundColor White
Write-Host "   ReDoc: http://localhost:8000/redoc" -ForegroundColor White
Write-Host ""

Write-Host "Management Commands:" -ForegroundColor Cyan
Write-Host ""
Write-Host "   Check status:" -ForegroundColor White
Write-Host "      Get-Service TrackPortBackend, TrackPortFrontend" -ForegroundColor Gray
Write-Host ""
Write-Host "   Stop services:" -ForegroundColor White
Write-Host "      Stop-Service TrackPortBackend, TrackPortFrontend" -ForegroundColor Gray
Write-Host ""
Write-Host "   Start services:" -ForegroundColor White
Write-Host "      Start-Service TrackPortBackend, TrackPortFrontend" -ForegroundColor Gray
Write-Host ""
Write-Host "   View backend logs:" -ForegroundColor White
Write-Host "      Get-Content $logPath\backend.log -Tail 50" -ForegroundColor Gray
Write-Host ""
Write-Host "   View frontend logs:" -ForegroundColor White
Write-Host "      Get-Content $logPath\frontend.log -Tail 50" -ForegroundColor Gray
Write-Host ""

Write-Host "Next Steps:" -ForegroundColor Yellow
Write-Host "   1. Restart your computer to verify auto-start" -ForegroundColor White
Write-Host "   2. After reboot, wait 5-10 seconds for services to start" -ForegroundColor White
Write-Host "   3. Visit http://localhost:5173 to access the application" -ForegroundColor White
Write-Host "   4. All API calls will automatically connect to the backend" -ForegroundColor White
Write-Host ""

Write-Host "Tip:" -ForegroundColor Cyan
Write-Host "   To uninstall services later, run:" -ForegroundColor White
Write-Host "      nssm\nssm.exe remove TrackPortBackend confirm" -ForegroundColor Gray
Write-Host "      nssm\nssm.exe remove TrackPortFrontend confirm" -ForegroundColor Gray
Write-Host ""
