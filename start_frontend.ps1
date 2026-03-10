# Start Frontend Development Server
Write-Host "⚛️  Starting Frontend (Vite)..." -ForegroundColor Cyan
Write-Host "Frontend will be available at: http://localhost:5173" -ForegroundColor Green
Write-Host ""
Write-Host "Features available:" -ForegroundColor Yellow
Write-Host "  • Live tracking map" -ForegroundColor White
Write-Host "  • Real-time notifications" -ForegroundColor White
Write-Host "  • Shipment details with route visualization" -ForegroundColor White
Write-Host "  • Analytics dashboard" -ForegroundColor White
Write-Host ""
Write-Host "Press Ctrl+C to stop the frontend" -ForegroundColor Yellow
Write-Host ""

cd frontend

# Check if node_modules exist
if (-not (Test-Path "node_modules")) {
    Write-Host "📦 Installing dependencies (first time only)..." -ForegroundColor Yellow
    npm install
}

npm run dev
