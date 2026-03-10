@echo off
REM Start Backend API
REM This opens a new terminal window and starts the backend

title TrackPort Backend API
cd /d "d:\SD card\Shipping Tracking\backend"

echo.
echo Starting Backend API...
echo Port: 8000
echo Docs: http://localhost:8000/docs
echo.

python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

pause
