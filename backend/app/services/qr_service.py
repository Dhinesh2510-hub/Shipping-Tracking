import qrcode
import socket
from io import BytesIO
import logging
from ..config import settings

logger = logging.getLogger(__name__)

class QRService:
    @staticmethod
    def get_local_ip() -> str:
        """Attempts to find the local network IP address."""
        if settings.MOBILE_SCAN_HOST:
            return settings.MOBILE_SCAN_HOST
            
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            # 10.255.255.255 is an invalid address but works for finding local interface
            s.connect(('10.255.255.255', 1))
            IP = s.getsockname()[0]
        except Exception:
            IP = 'localhost'
        finally:
            s.close()
        return IP

    @staticmethod
    def generate_tracking_qr(tracking_number: str) -> BytesIO:
        """
        Generates a QR code for a tracking number.
        The QR code contains the URL to the tracking page accessible from the local network.
        """
        host = QRService.get_local_ip()
        # Use port 5173 as it's the default for Vite which is serving on --host
        tracking_url = f"http://{host}:{settings.MOBILE_SCAN_PORT}/dashboard/shipments/{tracking_number}"
        
        logger.info(f"Generating QR code for mobile sync: {tracking_url}")
        
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(tracking_url)
        qr.make(fit=True)

        img = qr.make_image(fill_color="black", back_color="white")
        
        buf = BytesIO()
        img.save(buf)
        buf.seek(0)
        return buf

    @staticmethod
    def generate_direct_map_qr(lat: float, lng: float) -> BytesIO:
        """
        Generates a QR code that links directly to Google Maps for a given location.
        """
        map_url = f"https://www.google.com/maps?q={lat},{lng}"
        
        logger.info(f"Generating Direct Map QR: {map_url}")
        
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(map_url)
        qr.make(fit=True)

        img = qr.make_image(fill_color="#14b8a6", back_color="white")
        
        buf = BytesIO()
        img.save(buf)
        buf.seek(0)
        return buf
