from .base import BaseCourierAdapter
from typing import Dict, Any
import random
from datetime import datetime, timedelta

class DTDCAdapter(BaseCourierAdapter):
    def track_shipment(self, tracking_number: str) -> Dict[str, Any]:
        statuses = ["Booked", "In Transit", "Reached Destination", "Out for Delivery", "Delivered"]
        current_status = random.choice(statuses)
        
        return {
            "status": current_status,
            "location": "Chennai, TN",
            "timestamp": datetime.now().isoformat(),
            "estimated_delivery": (datetime.now() + timedelta(days=4)).isoformat(),
            "events": [
                {
                    "status": "Booked",
                    "location": "Thoothukudi, TN",
                    "timestamp": (datetime.now() - timedelta(days=3)).isoformat(),
                    "description": "Shipment booked"
                }
            ]
        }

    def validate_tracking_number(self, tracking_number: str) -> bool:
        return len(tracking_number) == 10 and tracking_number.isalnum()
