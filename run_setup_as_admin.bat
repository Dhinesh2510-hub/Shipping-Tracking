@echo off
REM Auto-run setup as Administrator
REM This batch file elevates to admin and runs the setup script

if not "%1"=="am_admin" (
    powershell -Command "Start-Process cmd.exe -ArgumentList 'cmd /c %~s0 am_admin' -Verb runAs"
    exit /b
)

cd /d "d:\SD card\Shipping Tracking"

REM Run the setup script
powershell -NoProfile -ExecutionPolicy Bypass -Command ".\setup_autostartup_complete.ps1"

pause
