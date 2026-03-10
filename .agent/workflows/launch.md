---
description: Unified Auto-Start and Resilient Connection Workflow
---

This workflow automates the starting of all logistics tracking components (Redis, FastAPI, Celery, and Vite) and ensures the frontend automatically reconnects to the backend if the connection is lost or after a system restart.

### 1. Unified Launch Command
To start the entire ecosystem with a single command, open a terminal in the project root directory and run:

// turbo
```powershell
npm start
```

This will automatically:
- Start the **Redis** server (minimized).
- Launch the **FastAPI** backend hub.
- Initialize the **Celery** automation workers.
- Start the **Aurore/Vite** frontend web interface.

### 2. Automatic Reconnection
The system is now configured with **Exponential Backoff Reconnection**.
- If you shutdown the backend or restart your system, the frontend will automatically attempt to reconnect.
- Reconnection attempts happen every 1s, then 2s, 4s, etc. (up to 30s) until the link is restored.
- **Visual Confirmation**: You will see "Live Telemetry Active" on the shipment map as soon as the connection is established.

### 3. Troubleshooting
If components fail to start:
- Ensure **Redis** is installed and available in your system path.
- Verify your `.env` configuration in the `backend` folder.
- If the PowerShell script fails due to execution policy, run: `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`
