from .base import BaseCourierAdapter
from typing import Dict, Any
import random
from datetime import datetime, timedelta

class DelhiveryAdapter(BaseCourierAdapter):
    def track_shipment(self, tracking_number: str) -> Dict[str, Any]:
        statuses = ["Pending", "Manifested", "In Transit", "Out for Delivery", "Delivered"]
        current_status = random.choice(statuses)
        
        return {
            "status": current_status,
            "location": "Chennai, TN",
            "timestamp": datetime.now().isoformat(),
            "estimated_delivery": (datetime.now() + timedelta(days=3)).isoformat(),
            "events": [
                {
                    "status": "Manifested",
                    "location": "Coimbatore, TN",
                    "timestamp": (datetime.now() - timedelta(days=2)).isoformat(),
                    "description": "Shipment details received"
                },
                {
                    "status": current_status,
                    "location": "Chennai, TN",
                    "timestamp": datetime.now().isoformat(),
                    "description": f"Delhivery update: {current_status}"
                }
            ]
        }

    def validate_tracking_number(self, tracking_number: str) -> bool:
        return tracking_number.isdigit() and len(tracking_number) >= 10
