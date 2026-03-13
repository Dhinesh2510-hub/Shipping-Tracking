import sys
import os

# Add the backend directory to sys.path to allow imports
backend_path = os.path.abspath(os.path.join(os.getcwd(), 'backend'))
sys.path.append(backend_path)

from app.services.qr_service import QRService

try:
    ip = QRService.get_local_ip()
    print(f"DETECTED_IP: {ip}")
except Exception as e:
    print(f"ERROR: {e}")
