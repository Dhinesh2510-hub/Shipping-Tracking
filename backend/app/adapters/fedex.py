from .base import BaseCourierAdapter
from typing import Dict, Any
import random
from datetime import datetime, timedelta

class FedExAdapter(BaseCourierAdapter):
    def track_shipment(self, tracking_number: str) -> Dict[str, Any]:
        # Mocking FedEx API response
        statuses = ["Picked up", "In transit", "Arrived at FedEx location", "Out for delivery", "Delivered"]
        current_status = random.choice(statuses)
        
        return {
            "status": current_status,
            "location": "Salem, TN",
            "timestamp": datetime.now().isoformat(),
            "estimated_delivery": (datetime.now() + timedelta(days=2)).isoformat(),
            "events": [
                {
                    "status": "Picked up",
                    "location": "Erode, TN",
                    "timestamp": (datetime.now() - timedelta(days=1)).isoformat(),
                    "description": "Shipment picked up by FedEx"
                },
                {
                    "status": current_status,
                    "location": "Salem, TN",
                    "timestamp": datetime.now().isoformat(),
                    "description": f"Shipment status update: {current_status}"
                }
            ]
        }

    def validate_tracking_number(self, tracking_number: str) -> bool:
        return len(tracking_number) >= 12
