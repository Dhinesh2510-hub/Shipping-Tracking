# Start only Backend API with auto-reload
Write-Host "🔌 Starting Backend API..." -ForegroundColor Cyan
Write-Host "Server will be available at: http://localhost:8000" -ForegroundColor Green
Write-Host "API Docs: http://localhost:8000/docs" -ForegroundColor Green
Write-Host ""
Write-Host "Press Ctrl+C to stop the server" -ForegroundColor Yellow
Write-Host ""

cd backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
