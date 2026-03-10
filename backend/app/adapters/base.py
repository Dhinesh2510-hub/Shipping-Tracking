from abc import ABC, abstractmethod
from typing import Dict, Any, List

class BaseCourierAdapter(ABC):
    @abstractmethod
    def track_shipment(self, tracking_number: str) -> Dict[str, Any]:
        """
        Fetch tracking details and return normalized JSON:
        {
            "status": str,
            "location": str,
            "timestamp": str,
            "estimated_delivery": str,
            "events": List[Dict]
        }
        """
        pass

    @abstractmethod
    def validate_tracking_number(self, tracking_number: str) -> bool:
        """Validate format of tracking number"""
        pass
