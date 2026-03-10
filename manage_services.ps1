# Manage TrackPort Services
# Check status, view logs, start/stop services

Write-Host "╔════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║         TrackPort Services Manager                    ║" -ForegroundColor Cyan
Write-Host "╚════════════════════════════════════════════════════════╝" -ForegroundColor Cyan
Write-Host ""

Write-Host "What would you like to do?" -ForegroundColor Yellow
Write-Host ""
Write-Host "1. Check service status" -ForegroundColor White
Write-Host "2. Start all services" -ForegroundColor White
Write-Host "3. Stop all services" -ForegroundColor White
Write-Host "4. View Backend API logs" -ForegroundColor White
Write-Host "5. View Celery Worker logs" -ForegroundColor White
Write-Host "6. Restart all services" -ForegroundColor White
Write-Host "7. Exit" -ForegroundColor White
Write-Host ""

$choice = Read-Host "Enter your choice (1-7)"

$logPath = "$PSScriptRoot\logs"

switch ($choice) {
    "1" {
        Write-Host ""
        Write-Host "📊 Service Status:" -ForegroundColor Cyan
        Write-Host ""
        
        $services = @("redis", "TrackPortBackend", "TrackPortCelery")
        foreach ($service in $services) {
            $svc = Get-Service -Name $service -ErrorAction SilentlyContinue
            if ($svc) {
                $status = $svc.Status
                $statusColor = if ($status -eq "Running") { "Green" } else { "Yellow" }
                $statusSymbol = if ($status -eq "Running") { "✅" } else { "⏸️ " }
                Write-Host "$statusSymbol $service : $status" -ForegroundColor $statusColor
            } else {
                Write-Host "❌ $service : NOT INSTALLED" -ForegroundColor Red
            }
        }
        
        Write-Host ""
        
        # Also check Redis connectivity
        try {
            $ping = redis-cli ping
            if ($ping -eq "PONG") {
                Write-Host "🔗 Redis connection: ✅ OK" -ForegroundColor Green
            }
        } catch {
            Write-Host "🔗 Redis connection: ❌ Failed" -ForegroundColor Red
        }
    }
    
    "2" {
        Write-Host ""
        Write-Host "🚀 Starting all services..." -ForegroundColor Yellow
        
        $services = @("redis", "TrackPortBackend", "TrackPortCelery")
        foreach ($service in $services) {
            try {
                $svc = Get-Service -Name $service -ErrorAction SilentlyContinue
                if ($svc) {
                    if ($svc.Status -ne "Running") {
                        Start-Service -Name $service
                        Start-Sleep -Seconds 1
                        Write-Host "✅ Started $service" -ForegroundColor Green
                    } else {
                        Write-Host "⏸️  $service already running" -ForegroundColor Gray
                    }
                }
            } catch {
                Write-Host "❌ Failed to start $service" -ForegroundColor Red
            }
        }
        Write-Host ""
    }
    
    "3" {
        Write-Host ""
        Write-Host "⏹️  Stopping all services..." -ForegroundColor Yellow
        
        $services = @("TrackPortCelery", "TrackPortBackend", "redis")
        foreach ($service in $services) {
            try {
                $svc = Get-Service -Name $service -ErrorAction SilentlyContinue
                if ($svc) {
                    if ($svc.Status -eq "Running") {
                        Stop-Service -Name $service -Force
                        Start-Sleep -Seconds 1
                        Write-Host "✅ Stopped $service" -ForegroundColor Green
                    } else {
                        Write-Host "⏸️  $service already stopped" -ForegroundColor Gray
                    }
                }
            } catch {
                Write-Host "❌ Failed to stop $service" -ForegroundColor Red
            }
        }
        Write-Host ""
    }
    
    "4" {
        Write-Host ""
        Write-Host "📝 Backend API Logs:" -ForegroundColor Cyan
        Write-Host ""
        
        $logFile = "$logPath\backend.log"
        if (Test-Path $logFile) {
            Get-Content $logFile -Tail 100 | Write-Host
        } else {
            Write-Host "❌ Log file not found: $logFile" -ForegroundColor Red
        }
        Write-Host ""
    }
    
    "5" {
        Write-Host ""
        Write-Host "📝 Celery Worker Logs:" -ForegroundColor Cyan
        Write-Host ""
        
        $logFile = "$logPath\celery.log"
        if (Test-Path $logFile) {
            Get-Content $logFile -Tail 100 | Write-Host
        } else {
            Write-Host "❌ Log file not found: $logFile" -ForegroundColor Red
        }
        Write-Host ""
    }
    
    "6" {
        Write-Host ""
        Write-Host "🔄 Restarting all services..." -ForegroundColor Yellow
        
        # Stop in reverse order
        $stopOrder = @("TrackPortCelery", "TrackPortBackend", "redis")
        foreach ($service in $stopOrder) {
            try {
                $svc = Get-Service -Name $service -ErrorAction SilentlyContinue
                if ($svc -and $svc.Status -eq "Running") {
                    Stop-Service -Name $service -Force
                    Write-Host "⏹️  Stopped $service" -ForegroundColor Yellow
                }
            } catch { }
        }
        
        Start-Sleep -Seconds 3
        
        # Start in order
        $startOrder = @("redis", "TrackPortBackend", "TrackPortCelery")
        foreach ($service in $startOrder) {
            try {
                $svc = Get-Service -Name $service -ErrorAction SilentlyContinue
                if ($svc) {
                    Start-Service -Name $service
                    Write-Host "✅ Started $service" -ForegroundColor Green
                    Start-Sleep -Seconds 2
                }
            } catch {
                Write-Host "❌ Failed to start $service" -ForegroundColor Red
            }
        }
        Write-Host ""
        Write-Host "✅ All services restarted" -ForegroundColor Green
        Write-Host ""
    }
    
    "7" {
        Write-Host ""
        Write-Host "Goodbye!" -ForegroundColor Cyan
        exit
    }
    
    default {
        Write-Host ""
        Write-Host "❌ Invalid choice" -ForegroundColor Red
        Write-Host ""
    }
}

# Prompt to run again
$again = Read-Host "Run another command? (Y/N)"
if ($again -eq "Y") {
    & $PSScriptRoot\manage_services.ps1
}
