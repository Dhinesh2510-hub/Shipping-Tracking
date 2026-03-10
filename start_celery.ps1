# Start Celery Worker for Processing Notifications
Write-Host "📨 Starting Celery Worker (Notification Processor)..." -ForegroundColor Cyan
Write-Host "This worker processes shipment notifications in the background" -ForegroundColor Green
Write-Host ""
Write-Host "The worker will:" -ForegroundColor Yellow
Write-Host "  • Monitor for shipment status changes" -ForegroundColor White
Write-Host "  • Send emails when shipments are updated" -ForegroundColor White
Write-Host "  • Trigger push notifications" -ForegroundColor White
Write-Host "  • Update WhatsApp messages (when integrated)" -ForegroundColor White
Write-Host ""
Write-Host "Press Ctrl+C to stop the worker" -ForegroundColor Yellow
Write-Host ""

cd backend
celery -A app.tasks.celery_app worker --loglevel=info
