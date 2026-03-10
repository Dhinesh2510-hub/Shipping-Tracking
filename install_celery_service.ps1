# Install Celery Worker as Windows Service
# Run as Administrator
# This makes the notification processor automatically start on system boot

Write-Host "Installing Celery Worker as Windows Service..." -ForegroundColor Cyan
Write-Host "=================================================" -ForegroundColor Cyan

# Check if running as Administrator
$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole] "Administrator")
if (-not $isAdmin) {
    Write-Host "Error: Run this script as Administrator" -ForegroundColor Red
    Write-Host "Right-click PowerShell and choose Run as Administrator" -ForegroundColor Yellow
    exit
}

$serviceName = "TrackPortCelery"
$displayName = "TrackPort Celery Worker (Notifications)"
$backendPath = "$PSScriptRoot\backend"

Write-Host ""
Write-Host "Configuration:" -ForegroundColor Yellow
Write-Host "   Service Name: $serviceName" -ForegroundColor White
Write-Host "   Display Name: $displayName" -ForegroundColor White
Write-Host "   Backend Path: $backendPath" -ForegroundColor White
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
    Write-Host "   3. Extract to: $PSScriptRoot\nssm" -ForegroundColor White
    Write-Host "   4. Run this script again" -ForegroundColor White
    exit
}

# Find celery executable
$celeryPath = (python -m site --user-scripts) 2>$null
if (-not $celeryPath) {
    $celeryPath = (python -c "import site; print(site.getsitepackages()[0])") 2>$null
    $celeryPath = Join-Path $celeryPath "..\Scripts"
}
$celeryExe = Join-Path $celeryPath "celery.exe"

if (-not (Test-Path $celeryExe)) {
    # Try alternative approach
    Write-Host "Using celery via python -m" -ForegroundColor Yellow
    $celeryExe = "python"
    $args = "-m", "celery", "-A", "app.tasks.celery_app", "worker", "--loglevel=info"
} else {
    Write-Host "Found celery at: $celeryExe" -ForegroundColor Green
    $args = "-A", "app.tasks.celery_app", "worker", "--loglevel=info"
}

# Create service
& $nssmPath install $serviceName $celeryExe $args

if ($LASTEXITCODE -eq 0) {
    Write-Host "Service created successfully" -ForegroundColor Green
} else {
    Write-Host "Failed to create service" -ForegroundColor Red
    exit
}

# Configure service options with NSSM
Write-Host ""
Write-Host "⚙️  Configuring service options..." -ForegroundColor Yellow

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
& $nssmPath set $serviceName AppStdout "$logPath\celery.log"
& $nssmPath set $serviceName AppStderr "$logPath\celery.log"

# Set environment variable for Python path
& $nssmPath set $serviceName AppEnvironmentExtra "PYTHONPATH=$backendPath"

Write-Host "Service configured" -ForegroundColor Green
Write-Host ""

# Add delay before starting (wait for backend to be ready)
Write-Host "Waiting for backend to initialize..." -ForegroundColor Yellow
Start-Sleep -Seconds 5

# Start the service
Write-Host "Starting service..." -ForegroundColor Yellow
Start-Service -Name $serviceName
Start-Sleep -Seconds 3

# Verify service is running
$service = Get-Service -Name $serviceName
if ($service.Status -eq "Running") {
    Write-Host "Service is running!" -ForegroundColor Green
    Write-Host ""
    Write-Host "Celery Worker is now installed as a Windows Service!" -ForegroundColor Green
    Write-Host ""
    Write-Host "Status:" -ForegroundColor Cyan
    Write-Host "   - $serviceName is now running" -ForegroundColor White
    Write-Host "   - Will start automatically on system boot" -ForegroundColor White
    Write-Host "   - Will restart automatically on failure" -ForegroundColor White
    Write-Host "   - Processes shipment notifications in background" -ForegroundColor White
    Write-Host ""
    Write-Host "Logs:" -ForegroundColor Cyan
    Write-Host "   $logPath\celery.log" -ForegroundColor White
    Write-Host ""
    Write-Host "What it does:" -ForegroundColor Cyan
    Write-Host "   - Listens for tasks in Redis queue" -ForegroundColor White
    Write-Host "   - Sends emails on shipment status changes" -ForegroundColor White
    Write-Host "   - Updates shipment locations every 30 seconds" -ForegroundColor White
    Write-Host "   - Runs push notifications" -ForegroundColor White
} else {
    Write-Host "Service failed to start" -ForegroundColor Red
    Write-Host ""
    Write-Host "Check logs for details:" -ForegroundColor Yellow
    if (Test-Path "$logPath\celery.log") {
        Get-Content "$logPath\celery.log" -Tail 20
    }
    exit
}
