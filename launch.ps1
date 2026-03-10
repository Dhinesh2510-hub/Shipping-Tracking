# TrackPort v2.0 Unified Launcher (Robust Edition)
Write-Host "[LOGS] Initializing TrackPort Production Environment..." -ForegroundColor Cyan

function Test-DockerReady {
    try {
        # Check if we can actually list containers, which requires a working pipe
        $ps = & docker ps 2>$null
        if ($LASTEXITCODE -eq 0) {
            return $true
        }
    } catch {}
    return $false
}

# 1. Check Initial Status
$IsDockerUp = Test-DockerReady

if (-not $IsDockerUp) {
    Write-Host "[INFO] Docker engine not responsive. Checking for Docker Desktop..." -ForegroundColor Yellow
    
    $Paths = @(
        "C:\Program Files\Docker\Docker\Docker Desktop.exe",
        "C:\Program Files (x86)\Docker\Docker\Docker Desktop.exe",
        "${env:ProgramFiles}\Docker\Docker\Docker Desktop.exe"
    )

    $ExeFound = $null
    foreach ($P in $Paths) {
        if (Test-Path $P) {
            $ExeFound = $P
            break
        }
    }

    if ($null -eq $ExeFound) {
        Write-Host "[ERROR] Docker Desktop executable not found. Please start it manually." -ForegroundColor Red
        return
    }

    Write-Host "[INFO] Starting Docker Desktop ($ExeFound)..." -ForegroundColor Gray
    Start-Process $ExeFound
    
    Write-Host "[WAIT] Waiting for Docker pipe to bind (this takes 30-60s)..." -ForegroundColor Yellow
    for ($i=0; $i -lt 45; $i++) {
        Write-Host "." -NoNewline
        Start-Sleep -Seconds 2
        if (Test-DockerReady) {
            Write-Host " [OK]" -ForegroundColor Green
            $IsDockerUp = $true
            # Mandatory cooldown to ensure docker-compose doesn't trip over a "just-opened" pipe
            Start-Sleep -Seconds 5
            break
        }
    }
    Write-Host ""
}

if ($IsDockerUp) {
    Write-Host "[INFRA] Orchestrating Logistics Fleet containers..." -ForegroundColor Yellow
    & docker-compose up -d
    
    if ($LASTEXITCODE -ne 0) {
        Write-Host "[RETRY] First attempt failed. Waiting 10s and retrying orchestration..." -ForegroundColor Gray
        Start-Sleep -Seconds 10
        & docker-compose up -d
    }

    if ($LASTEXITCODE -eq 0) {
        Write-Host "[SUCCESS] All systems are online! Access at http://localhost:8080" -ForegroundColor Green
    } else {
        Write-Host "[ERROR] Orchestration failed. Please check Docker Desktop's status dashboard." -ForegroundColor Red
    }
} else {
    Write-Host "[ERROR] Docker engine timed out. Please verify Docker Desktop is running and in 'Green' state." -ForegroundColor Red
}
