# Simple Backend + Frontend Auto-Startup Setup
# Run this as Administrator in PowerShell

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "TrackPort Auto-Startup Setup" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Verify Administrator
$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole] "Administrator")
if (-not $isAdmin) {
    Write-Host "[ERROR] This script requires Administrator privileges!" -ForegroundColor Red
    Write-Host ""
    Write-Host "Instructions:" -ForegroundColor Yellow
    Write-Host "1. Right-click PowerShell" -ForegroundColor White
    Write-Host "2. Select 'Run as Administrator'" -ForegroundColor White
    Write-Host "3. Paste and run this command:" -ForegroundColor White
    Write-Host ""
    Write-Host "cd 'd:\SD card\Shipping Tracking'; .\setup_simple.ps1" -ForegroundColor Cyan
    Write-Host ""
    exit
}

Write-Host "[OK] Running as Administrator" -ForegroundColor Green
Write-Host ""

# Set working directory
Set-Location "d:\SD card\Shipping Tracking"
$workDir = Get-Location
Write-Host "Working Directory: $workDir" -ForegroundColor Yellow
Write-Host ""

# ============ CREATE LOGS DIRECTORY ============
Write-Host "Creating logs directory..." -ForegroundColor Yellow
if (-not (Test-Path ".\logs")) {
    New-Item -ItemType Directory -Path ".\logs" -Force | Out-Null
    Write-Host "   [OK] Logs directory created" -ForegroundColor Green
}
Write-Host ""

# ============ BACKEND SERVICE ============
Write-Host "Setting up Backend Service..." -ForegroundColor Cyan
Write-Host "=================================" -ForegroundColor Cyan
Write-Host ""

$backendServiceName = "TrackPortBackend"
$frontendServiceName = "TrackPortFrontend"

# Remove existing services
$existingBackend = Get-Service -Name $backendServiceName -ErrorAction SilentlyContinue
if ($existingBackend) {
    Write-Host "Stopping existing backend service..." -ForegroundColor Yellow
    Stop-Service -Name $backendServiceName -Force -ErrorAction SilentlyContinue
    Start-Sleep -Seconds 1
    
    # Try to remove with SC
    sc.exe delete $backendServiceName | Out-Null
    Start-Sleep -Seconds 1
    Write-Host "   [OK] Removed old backend service" -ForegroundColor Green
}

$existingFrontend = Get-Service -Name $frontendServiceName -ErrorAction SilentlyContinue
if ($existingFrontend) {
    Write-Host "Stopping existing frontend service..." -ForegroundColor Yellow
    Stop-Service -Name $frontendServiceName -Force -ErrorAction SilentlyContinue
    Start-Sleep -Seconds 1
    
    # Try to remove with SC
    sc.exe delete $frontendServiceName | Out-Null
    Start-Sleep -Seconds 1
    Write-Host "   [OK] Removed old frontend service" -ForegroundColor Green
}

Write-Host ""

# ============ PYTHON BACKEND ============
Write-Host "Installing Backend as Windows Service..." -ForegroundColor Yellow

$pythonExe = (Get-Command python -ErrorAction SilentlyContinue).Source
if (-not $pythonExe) {
    Write-Host "[ERROR] Python not found!" -ForegroundColor Red
    exit
}

Write-Host "   Python: $pythonExe" -ForegroundColor Gray

# Create backend service with SC
$backendServiceCmd = "$pythonExe -u -m uvicorn app.main:app --host 0.0.0.0 --port 8000"
$backendPath = "$workDir\backend"

Write-Host "   Backend path: $backendPath" -ForegroundColor Gray
Write-Host "   Command: $backendServiceCmd" -ForegroundColor Gray

# Use NSSM to create backend service
$nssmExe = "$workDir\nssm\nssm.exe"
if (-not (Test-Path $nssmExe)) {
    Write-Host "[ERROR] NSSM not found at: $nssmExe" -ForegroundColor Red
    Write-Host "Please download NSSM from: https://nssm.cc/download" -ForegroundColor Yellow
    exit
}

# Create backend service
& $nssmExe install $backendServiceName $pythonExe "-m uvicorn app.main:app --host 0.0.0.0 --port 8000"
& $nssmExe set $backendServiceName AppDirectory $backendPath
& $nssmExe set $backendServiceName AppRestartDelay 5000
& $nssmExe set $backendServiceName Start SERVICE_AUTO_START
& $nssmExe set $backendServiceName AppStdout "$workDir\logs\backend.log"
& $nssmExe set $backendServiceName AppStderr "$workDir\logs\backend.log"

Write-Host "   [OK] Backend service installed" -ForegroundColor Green
Write-Host ""

# ============ NODE FRONTEND ============
Write-Host "Installing Frontend as Windows Service..." -ForegroundColor Yellow

$nodeExe = (Get-Command node -ErrorAction SilentlyContinue).Source
if (-not $nodeExe) {
    Write-Host "[ERROR] Node.js not found!" -ForegroundColor Red
    Write-Host "Please install Node.js from: https://nodejs.org/" -ForegroundColor Yellow
    exit
}

Write-Host "   Node.js: $nodeExe" -ForegroundColor Gray

$frontendPath = "$workDir\frontend"
Write-Host "   Frontend path: $frontendPath" -ForegroundColor Gray

# Check if npm packages are installed
if (-not (Test-Path "$frontendPath\node_modules")) {
    Write-Host "   Installing npm packages..." -ForegroundColor Cyan
    Push-Location $frontendPath
    npm install 2>&1 | Out-Null
    Pop-Location
    Write-Host "   [OK] npm packages installed" -ForegroundColor Green
}

# Create frontend service
& $nssmExe install $frontendServiceName $nodeExe "-e npm run dev"
& $nssmExe set $frontendServiceName AppDirectory $frontendPath
& $nssmExe set $frontendServiceName AppRestartDelay 5000
& $nssmExe set $frontendServiceName Start SERVICE_AUTO_START
& $nssmExe set $frontendServiceName AppStdout "$workDir\logs\frontend.log"
& $nssmExe set $frontendServiceName AppStderr "$workDir\logs\frontend.log"

Write-Host "   [OK] Frontend service installed" -ForegroundColor Green
Write-Host ""

# ============ START SERVICES ============
Write-Host "Starting services..." -ForegroundColor Yellow
Write-Host ""

Start-Service -Name $backendServiceName -ErrorAction SilentlyContinue
Start-Sleep -Seconds 2

Start-Service -Name $frontendServiceName -ErrorAction SilentlyContinue
Start-Sleep -Seconds 2

# ============ VERIFY ============
Write-Host "Verifying services..." -ForegroundColor Green
Write-Host "=================================" -ForegroundColor Green
Write-Host ""

$backendService = Get-Service -Name $backendServiceName -ErrorAction SilentlyContinue
$frontendService = Get-Service -Name $frontendServiceName -ErrorAction SilentlyContinue

if ($backendService) {
    $status = $backendService.Status
    $color = if ($status -eq "Running") { "Green" } else { "Yellow" }
    Write-Host "✓ Backend: $status" -ForegroundColor $color
} else {
    Write-Host "✗ Backend: NOT INSTALLED" -ForegroundColor Red
}

if ($frontendService) {
    $status = $frontendService.Status
    $color = if ($status -eq "Running") { "Green" } else { "Yellow" }
    Write-Host "✓ Frontend: $status" -ForegroundColor $color
} else {
    Write-Host "✗ Frontend: NOT INSTALLED" -ForegroundColor Red
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "Setup Complete!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""

Write-Host "Access your application:" -ForegroundColor Cyan
Write-Host "  Frontend: http://localhost:5173" -ForegroundColor White
Write-Host "  Backend: http://localhost:8000/docs" -ForegroundColor White
Write-Host ""

Write-Host "Services will start automatically on system boot." -ForegroundColor Yellow
Write-Host ""
