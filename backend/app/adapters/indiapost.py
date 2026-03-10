from .base import BaseCourierAdapter
from typing import Dict, Any
import random
from datetime import datetime, timedelta

class IndiaPostAdapter(BaseCourierAdapter):
    def track_shipment(self, tracking_number: str) -> Dict[str, Any]:
        statuses = ["Dispatched", "In Transit", "Out for Delivery", "Delivered"]
        current_status = random.choice(statuses)
        
        return {
            "status": current_status,
            "location": "Tiruppur, TN",
            "timestamp": datetime.now().isoformat(),
            "estimated_delivery": (datetime.now() + timedelta(days=5)).isoformat(),
            "events": [
                {
                    "status": "Booked",
                    "location": "Vellore, TN",
                    "timestamp": (datetime.now() - timedelta(days=4)).isoformat(),
                    "description": "Article booked"
                }
            ]
        }

    def validate_tracking_number(self, tracking_number: str) -> bool:
        return len(tracking_number) == 13 and tracking_number.endswith("IN")
