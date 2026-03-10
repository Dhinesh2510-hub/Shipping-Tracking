# Install Frontend Dev Server as Windows Service
# Run as Administrator
# This makes the frontend automatically start on system boot

Write-Host "Installing Frontend Dev Server as Windows Service..." -ForegroundColor Cyan
Write-Host "=================================================" -ForegroundColor Cyan

# Check if running as Administrator
$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole] "Administrator")
if (-not $isAdmin) {
    Write-Host "Error: Run this script as Administrator" -ForegroundColor Red
    Write-Host "Right-click PowerShell and choose Run as Administrator" -ForegroundColor Yellow
    exit
}

$serviceName = "TrackPortFrontend"
$displayName = "TrackPort Frontend (Vite Dev Server)"
$frontendPath = "$PSScriptRoot\frontend"
$nodeExe = (Get-Command node -ErrorAction SilentlyContinue).Source

if (-not $nodeExe) {
    Write-Host "Error: Node.js not found" -ForegroundColor Red
    Write-Host "Please install Node.js from https://nodejs.org/" -ForegroundColor Yellow
    exit
}

Write-Host ""
Write-Host "Configuration:" -ForegroundColor Yellow
Write-Host "   Service Name: $serviceName" -ForegroundColor White
Write-Host "   Display Name: $displayName" -ForegroundColor White
Write-Host "   Frontend Path: $frontendPath" -ForegroundColor White
Write-Host "   Node.js: $nodeExe" -ForegroundColor White
Write-Host ""

# Check if npm dependencies are installed
if (-not (Test-Path "$frontendPath\node_modules")) {
    Write-Host "npm dependencies not found. Installing..." -ForegroundColor Yellow
    Set-Location $frontendPath
    npm install
    Set-Location $PSScriptRoot
    Write-Host "npm dependencies installed" -ForegroundColor Green
    Write-Host ""
}

# Check if service already exists
$existingService = Get-Service -Name $serviceName -ErrorAction SilentlyContinue
if ($existingService) {
    Write-Host "Service already exists. Stopping and removing..." -ForegroundColor Yellow
    Stop-Service -Name $serviceName -Force
    Remove-Service -Name $serviceName -Force
    Start-Sleep -Seconds 2
}

# Check if NSSM is installed
$nssmPath = "$PSScriptRoot\nssm\nssm.exe"
if (-not (Test-Path $nssmPath)) {
    Write-Host "NSSM not found at: $nssmPath" -ForegroundColor Red
    Write-Host ""
    Write-Host "Download NSSM:" -ForegroundColor Cyan
    Write-Host "   1. Go to: https://nssm.cc/download" -ForegroundColor White
    Write-Host "   2. Download nssm-2.24-101-g897c7ad.zip (or latest)" -ForegroundColor White
    Write-Host "   3. Extract to: $PSScriptRoot\nssm" -ForegroundColor White
    Write-Host "   4. Run this script again" -ForegroundColor White
    exit
}

# Create service
Write-Host "Creating service with NSSM..." -ForegroundColor Yellow
# Use npm run dev to start the Vite dev server
& $nssmPath install $serviceName "$nodeExe" "-e" "npm run dev"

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
& $nssmPath set $serviceName AppDirectory $frontendPath

# Set to restart on failure
& $nssmPath set $serviceName AppRestartDelay 3000

# Set startup type to automatic
& $nssmPath set $serviceName Start SERVICE_AUTO_START

# Redirect output to log file
$logPath = "$PSScriptRoot\logs"
if (-not (Test-Path $logPath)) {
    New-Item -ItemType Directory -Path $logPath | Out-Null
}
& $nssmPath set $serviceName AppStdout "$logPath\frontend.log"
& $nssmPath set $serviceName AppStderr "$logPath\frontend.log"

# Set environment variables
& $nssmPath set $serviceName AppEnvironmentExtra "VITE_GOOGLE_MAPS_API_KEY=AIzaSyBV3epF9qx2JphGtcg52VppppYFFGHYT0c"

Write-Host "Service configured" -ForegroundColor Green
Write-Host ""

# Start the service
Write-Host "Starting service..." -ForegroundColor Yellow
Start-Service -Name $serviceName
Start-Sleep -Seconds 3

# Verify service is running
$service = Get-Service -Name $serviceName
if ($service.Status -eq "Running") {
    Write-Host "Service is running!" -ForegroundColor Green
    Write-Host ""
    Write-Host "Frontend Dev Server is now installed as a Windows Service!" -ForegroundColor Green
    Write-Host ""
    Write-Host "Status:" -ForegroundColor Cyan
    Write-Host "   - $serviceName is now running" -ForegroundColor White
    Write-Host "   - Will start automatically on system boot" -ForegroundColor White
    Write-Host "   - Will restart automatically on failure" -ForegroundColor White
    Write-Host ""
    Write-Host "Logs:" -ForegroundColor Cyan
    Write-Host "   $logPath\frontend.log" -ForegroundColor White
    Write-Host ""
    Write-Host "Access at:" -ForegroundColor Cyan
    Write-Host "   Frontend: http://localhost:5173" -ForegroundColor White
    Write-Host "   API (via proxy): http://localhost:5173/api/v1" -ForegroundColor White
} else {
    Write-Host "Service failed to start" -ForegroundColor Red
    Write-Host ""
    Write-Host "Check logs:" -ForegroundColor Yellow
    Get-EventLog -LogName System -Source nssm -Newest 5
    exit
}
