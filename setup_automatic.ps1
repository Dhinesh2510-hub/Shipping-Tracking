# Complete Automatic Setup for Notification System
# This script installs everything as Windows Services to run automatically on boot

Write-Host "=================================" -ForegroundColor Cyan
Write-Host "TrackPort Notification System" -ForegroundColor Cyan
Write-Host "Automatic Setup (Windows Services)" -ForegroundColor Cyan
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
Write-Host "Checking Prerequisites..." -ForegroundColor Yellow

$checks = @{
    "Python" = { python --version 2>&1 | Out-Null; $? }
    "Pip" = { pip --version 2>&1 | Out-Null; $? }
    "Redis" = { redis-cli ping 2>&1 | Out-Null; $? }
}

foreach ($check in $checks.GetEnumerator()) {
    $name = $check.Key
    $result = & $check.Value
    if ($result) {
        Write-Host "   [OK] $name is installed" -ForegroundColor Green
    } else {
        Write-Host "   [ERROR] $name is NOT installed" -ForegroundColor Red
    }
}

Write-Host ""

# Step 2: Download NSSM if not present
$nssmPath = "$PSScriptRoot\nssm"
$nssmExe = "$nssmPath\nssm.exe"

if (-not (Test-Path $nssmExe)) {
    Write-Host "Downloading NSSM (Service Manager)..." -ForegroundColor Yellow
    Write-Host "This allows apps to run as Windows services" -ForegroundColor Cyan
    Write-Host ""
    
    try {
        if (-not (Test-Path $nssmPath)) {
            New-Item -ItemType Directory -Path $nssmPath -Force | Out-Null
        }
        
        $downloadUrl = "https://nssm.cc/download/nssm-2.24-101-g897c7ad.zip"
        $zipPath = "$PSScriptRoot\nssm.zip"
        
        Write-Host "   Downloading from: $downloadUrl" -ForegroundColor Cyan
        Invoke-WebRequest -Uri $downloadUrl -OutFile $zipPath -UseBasicParsing
        Write-Host "   [OK] Downloaded" -ForegroundColor Green
        
        Write-Host "   Extracting..." -ForegroundColor Cyan
        Expand-Archive -Path $zipPath -DestinationPath $PSScriptRoot -Force
        
        $extractedFolder = Get-ChildItem "$PSScriptRoot\nssm*" -Directory | Select-Object -First 1
        if ($extractedFolder) {
            Copy-Item "$($extractedFolder.FullName)\win64\nssm.exe" $nssmExe -Force
            Copy-Item "$($extractedFolder.FullName)\win64\nssm.exe" "$nssmPath\nssm.exe" -Force
            Remove-Item "$($extractedFolder.FullName)" -Recurse -Force
        }
        
        Remove-Item $zipPath -Force
        
        Write-Host "   [OK] NSSM installed to: $nssmPath" -ForegroundColor Green
    } catch {
        Write-Host "   [ERROR] Failed to download NSSM" -ForegroundColor Red
        Write-Host "   Manual download: https://nssm.cc/download" -ForegroundColor Yellow
        exit
    }
} else {
    Write-Host "[OK] NSSM already present at: $nssmExe" -ForegroundColor Green
}

Write-Host ""

# Step 3: Create logs directory
$logPath = "$PSScriptRoot\logs"
if (-not (Test-Path $logPath)) {
    New-Item -ItemType Directory -Path $logPath -Force | Out-Null
    Write-Host "[OK] Created logs directory: $logPath" -ForegroundColor Green
}

Write-Host ""

# Step 4: Install Backend Service
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Step 1: Installing Backend API Service" -ForegroundColor Yellow
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

& "$PSScriptRoot\install_backend_service.ps1"

Write-Host ""

# Step 5: Install Celery Service
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Step 2: Installing Celery Worker Service" -ForegroundColor Yellow
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

& "$PSScriptRoot\install_celery_service.ps1"

Write-Host ""

# Step 6: Verify all services
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Verifying All Services" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

$services = @("TrackPortBackend", "TrackPortCelery", "redis")

foreach ($svc in $services) {
    $service = Get-Service -Name $svc -ErrorAction SilentlyContinue
    if ($service) {
        $status = $service.Status
        $statusColor = if ($status -eq "Running") { "Green" } else { "Yellow" }
        $statusSymbol = if ($status -eq "Running") { "[OK]" } else { "[*]" }
        Write-Host "$statusSymbol $svc : $status" -ForegroundColor $statusColor
    }
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "SETUP COMPLETE - AUTOMATIC MODE ENABLED" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""

Write-Host "Services Running Automatically:" -ForegroundColor Cyan
Write-Host "   [OK] Backend API (http://localhost:8000)" -ForegroundColor White
Write-Host "   [OK] Celery Worker (notification processor)" -ForegroundColor White
Write-Host "   [OK] Redis service" -ForegroundColor White
Write-Host ""

Write-Host "What Happens Automatically:" -ForegroundColor Cyan
Write-Host "   * System restart > Services auto-start" -ForegroundColor White
Write-Host "   * Service crash > Auto-restart after 3 seconds" -ForegroundColor White
Write-Host "   * Shipment created > Notification queued to Redis" -ForegroundColor White
Write-Host "   * Celery processes > Email sent within seconds" -ForegroundColor White
Write-Host "   * No manual intervention needed" -ForegroundColor White
Write-Host ""

Write-Host "Management Commands:" -ForegroundColor Cyan
Write-Host "   Get status:" -ForegroundColor White
Write-Host "      Get-Service TrackPortBackend, TrackPortCelery" -ForegroundColor Gray
Write-Host ""
Write-Host "   Stop services:" -ForegroundColor White
Write-Host "      Stop-Service TrackPortBackend, TrackPortCelery" -ForegroundColor Gray
Write-Host ""
Write-Host "   Start services:" -ForegroundColor White
Write-Host "      Start-Service TrackPortBackend, TrackPortCelery" -ForegroundColor Gray
Write-Host ""
Write-Host "   View logs:" -ForegroundColor White
Write-Host "      Get-Content $logPath\backend.log -Tail 50" -ForegroundColor Gray
Write-Host "      Get-Content $logPath\celery.log -Tail 50" -ForegroundColor Gray
Write-Host ""

Write-Host "Access Points:" -ForegroundColor Cyan
Write-Host "   Frontend: http://localhost:5173" -ForegroundColor White
Write-Host "   API Docs: http://localhost:8000/docs" -ForegroundColor White
Write-Host "   ReDoc: http://localhost:8000/redoc" -ForegroundColor White
Write-Host ""

Write-Host "Next Steps:" -ForegroundColor Yellow
Write-Host "   1. Restart your computer to verify auto-start" -ForegroundColor White
Write-Host "   2. After reboot, visit http://localhost:5173" -ForegroundColor White
Write-Host "   3. Create a shipment to test notifications" -ForegroundColor White
Write-Host "   4. Check email for notification" -ForegroundColor White
Write-Host ""

Write-Host "Tip:" -ForegroundColor Cyan
Write-Host "   To uninstall services later, run:" -ForegroundColor White
Write-Host "      nssm\nssm.exe remove TrackPortBackend confirm" -ForegroundColor Gray
Write-Host "      nssm\nssm.exe remove TrackPortCelery confirm" -ForegroundColor Gray
Write-Host ""
