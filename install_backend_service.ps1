# Install Backend API as Windows Service
# Run as Administrator
# This makes the backend automatically start on system boot

Write-Host "Installing Backend API as Windows Service..." -ForegroundColor Cyan
Write-Host "=================================================" -ForegroundColor Cyan

# Check if running as Administrator
$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole] "Administrator")
if (-not $isAdmin) {
    Write-Host "Error: Run this script as Administrator" -ForegroundColor Red
    Write-Host "Right-click PowerShell and choose Run as Administrator" -ForegroundColor Yellow
    exit
}

$serviceName = "TrackPortBackend"
$displayName = "TrackPort Backend API"
$pythonPath = (python -c "import sys; print(sys.executable)") 2>$null
$backendPath = "$PSScriptRoot\backend"
$uvicornScript = @"
import sys
import os
sys.path.insert(0, r'$backendPath')
os.chdir(r'$backendPath')
from app.main import app
import uvicorn
uvicorn.run(app, host='0.0.0.0', port=8000, log_level='info')
"@

Write-Host ""
Write-Host "Configuration:" -ForegroundColor Yellow
Write-Host "   Service Name: $serviceName" -ForegroundColor White
Write-Host "   Display Name: $displayName" -ForegroundColor White
Write-Host "   Backend Path: $backendPath" -ForegroundColor White
Write-Host "   Python: $pythonPath" -ForegroundColor White
Write-Host ""

# Check if service already exists
$existingService = Get-Service -Name $serviceName -ErrorAction SilentlyContinue
if ($existingService) {
    Write-Host "Service already exists. Stopping and removing..." -ForegroundColor Yellow
    Stop-Service -Name $serviceName -Force
    Remove-Service -Name $serviceName -Force
    Start-Sleep -Seconds 2
}

# Create the service using NSSM
Write-Host "Creating service with NSSM..." -ForegroundColor Yellow

# Check if NSSM is installed
$nssmPath = "$PSScriptRoot\\nssm\\nssm.exe"
if (-not (Test-Path $nssmPath)) {
    Write-Host "NSSM not found at: $nssmPath" -ForegroundColor Red
    Write-Host ""
    Write-Host "Download NSSM:" -ForegroundColor Cyan
    Write-Host "   1. Go to: https://nssm.cc/download" -ForegroundColor White
    Write-Host "   2. Download nssm-2.24-101-g897c7ad.zip (or latest)" -ForegroundColor White
    Write-Host "   3. Extract to: $PSScriptRoot\\nssm" -ForegroundColor White
    Write-Host "   4. Run this script again" -ForegroundColor White
    exit
}

# Create service
# build python command string without ambiguous quotes
$pythonCommand = "import sys; sys.path.insert(0, r'$backendPath'); exec(open(r'$PSScriptRoot\\backend_service.py').read())"
& $nssmPath install $serviceName $pythonPath "-c" $pythonCommand

if ($LASTEXITCODE -eq 0) {
    Write-Host "Service created successfully" -ForegroundColor Green
} else {
    Write-Host "Failed to create service" -ForegroundColor Red
    exit
}

# Configure service options with NSSM
Write-Host ""
Write-Host "Configuring service options..." -ForegroundColor Yellow

# Set AppDirectory
& $nssmPath set $serviceName AppDirectory $backendPath

# Set to restart on failure
& $nssmPath set $serviceName AppRestartDelay 3000

# Set startup type to automatic
& $nssmPath set $serviceName Start SERVICE_AUTO_START

# Redirect output to log file
$logPath = "$PSScriptRoot\logs"
if (-not (Test-Path $logPath)) {
    New-Item -ItemType Directory -Path $logPath | Out-Null
}
& $nssmPath set $serviceName AppStdout "$logPath\backend.log"
& $nssmPath set $serviceName AppStderr "$logPath\backend.log"

Write-Host "Service configured" -ForegroundColor Green
Write-Host ""

# Start the service
Write-Host "Starting service..." -ForegroundColor Yellow
Start-Service -Name $serviceName
Start-Sleep -Seconds 2

# Verify service is running
$service = Get-Service -Name $serviceName
if ($service.Status -eq "Running") {
    Write-Host "Service is running!" -ForegroundColor Green
    Write-Host ""
    Write-Host "Backend API is now installed as a Windows Service!" -ForegroundColor Green
    Write-Host ""
    Write-Host "Status:" -ForegroundColor Cyan
    Write-Host "   - $serviceName is now running" -ForegroundColor White
    Write-Host "   - Will start automatically on system boot" -ForegroundColor White
    Write-Host "   - Will restart automatically on failure" -ForegroundColor White
    Write-Host ""
    Write-Host "Logs:" -ForegroundColor Cyan
    Write-Host "   $logPath\backend.log" -ForegroundColor White
    Write-Host ""
    Write-Host "Access at:" -ForegroundColor Cyan
    Write-Host "   API: http://localhost:8000" -ForegroundColor White
    Write-Host "   Docs: http://localhost:8000/docs" -ForegroundColor White
} else {
    Write-Host "Service failed to start" -ForegroundColor Red
    Write-Host ""
    Write-Host "Check logs:" -ForegroundColor Yellow
    Get-EventLog -LogName System -Source nssm -Newest 5
    exit
}
