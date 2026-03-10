from .base import BaseCourierAdapter
from typing import Dict, Any
import random
from datetime import datetime, timedelta

class BlueDartAdapter(BaseCourierAdapter):
    def track_shipment(self, tracking_number: str) -> Dict[str, Any]:
        statuses = ["In Transit", "Shipment Arrived", "Out for Delivery", "Delivered"]
        current_status = random.choice(statuses)
        
        return {
            "status": current_status,
            "location": "Madurai, TN",
            "timestamp": datetime.now().isoformat(),
            "estimated_delivery": (datetime.now() + timedelta(days=1)).isoformat(),
            "events": [
                {
                    "status": "In Transit",
                    "location": "Trichy, TN",
                    "timestamp": (datetime.now() - timedelta(hours=5)).isoformat(),
                    "description": "Shipment in transit"
                }
            ]
        }

    def validate_tracking_number(self, tracking_number: str) -> bool:
        return len(tracking_number) == 9 and tracking_number.isdigit()
