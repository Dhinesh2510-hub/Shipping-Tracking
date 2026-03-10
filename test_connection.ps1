Write-Host "Connection Test" -ForegroundColor Cyan
Write-Host "===============" -ForegroundColor Cyan
Write-Host ""

$backend = Get-Process | Where-Object { $_.Name -eq "python" } | Select-Object -First 1
$frontend = Get-Process | Where-Object { $_.Name -eq "node" } | Select-Object -First 1

Write-Host "Backend Status:" -ForegroundColor Yellow
if ($backend) { 
    Write-Host "  [OK] Running (PID: $($backend.Id))" -ForegroundColor Green 
} else { 
    Write-Host "  [NOT RUNNING] Start backend with: python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000" -ForegroundColor Red 
}

Write-Host ""
Write-Host "Frontend Status:" -ForegroundColor Yellow
if ($frontend) { 
    Write-Host "  [OK] Running (PID: $($frontend.Id))" -ForegroundColor Green 
} else { 
    Write-Host "  [NOT RUNNING] Start frontend with: npm run dev" -ForegroundColor Red 
}

Write-Host ""
Write-Host "Connection:" -ForegroundColor Yellow
Write-Host "  Frontend: http://localhost:5173" -ForegroundColor Cyan
Write-Host "  Backend:  http://localhost:8000" -ForegroundColor Cyan
Write-Host "  API Docs: http://localhost:8000/docs" -ForegroundColor Cyan
