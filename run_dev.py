import subprocess
import os
import signal
import sys
import time

def run_services():
    root_dir = os.path.dirname(os.path.abspath(__file__))
    backend_dir = os.path.join(root_dir, "backend")
    frontend_dir = os.path.join(root_dir, "frontend")
    venv_python = os.path.join(root_dir, ".venv", "Scripts", "python.exe")

    if not os.path.exists(venv_python):
        print(f"❌ Error: Virtual environment not found at {venv_python}")
        return

    print("🚀 Starting TrackPort Unified Development Environment...")

    processes = []

    try:
        # 1. Start Backend (Uvicorn)
        print("📥 Starting Backend (Port 8000)...")
        backend_proc = subprocess.Popen(
            [venv_python, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8000", "--reload"],
            cwd=backend_dir
        )
        processes.append(backend_proc)

        # 2. Wait a moment for backend to initialize
        time.sleep(2)

        # 3. Start Frontend (Vite)
        print("🎨 Starting Frontend (Port 5173)...")
        frontend_proc = subprocess.Popen(
            ["npm", "run", "dev"],
            cwd=frontend_dir,
            shell=True
        )
        processes.append(frontend_proc)

        print("\n✅ Both services are starting!")
        print("👉 Frontend: http://localhost:5173")
        print("👉 Backend API: http://localhost:8000/api/v1")
        print("\nPress Ctrl+C to stop both services.\n")

        # Keep the script running
        while True:
            time.sleep(1)
            # Check if any process has exited
            if backend_proc.poll() is not None:
                print("❌ Backend stopped unexpectedly.")
                break
            if frontend_proc.poll() is not None:
                print("❌ Frontend stopped unexpectedly.")
                break

    except KeyboardInterrupt:
        print("\n👋 Stopping services...")
    finally:
        for p in processes:
            try:
                if os.name == 'nt':
                     subprocess.call(['taskkill', '/F', '/T', '/PID', str(p.pid)])
                else:
                     p.terminate()
            except:
                pass
        print("✅ Services stopped.")

if __name__ == "__main__":
    run_services()
