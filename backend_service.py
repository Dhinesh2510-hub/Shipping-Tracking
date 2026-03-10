# Backend API Service Entry Point
# This file is run by the Windows service to start the API

import sys
import os

# Add backend to path
backend_path = os.path.dirname(os.path.abspath(__file__))
backend_path = os.path.join(backend_path, 'backend')
sys.path.insert(0, backend_path)

# Change to backend directory
os.chdir(backend_path)

# Import and run the app
if __name__ == '__main__':
    from app.main import app
    import uvicorn
    
    # Run with bindings to all interfaces
    uvicorn.run(
        app,
        host='0.0.0.0',
        port=8000,
        log_level='info',
        access_log=True
    )
