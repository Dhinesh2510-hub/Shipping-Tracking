from datetime import datetime
from sqlalchemy.orm import Session
from app.models.models import AnomalyLog, Shipment
from math import radians, cos, sin, asin, sqrt

def haversine(lon1, lat1, lon2, lat2):
    """Calculate the great circle distance between two points on the earth."""
    lon1, lat1, lon2, lat2 = map(radians, [lon1, lat1, lon2, lat2])
    dlon = lon2 - lon1 
    dlat = lat2 - lat1 
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * asin(sqrt(a)) 
    r = 6371 # Radius of earth in kilometers
    return c * r

class SecurityService:
    MAX_SPEED_KMPH = 150  # km/h threshold for impossible travel

    @staticmethod
    def detect_anomalies(db: Session, shipment: Shipment, new_lat: float, new_lng: float):
        anomalies = []
        
        # 1. Velocity Anomaly (Impossible Travel)
        if shipment.current_lat and shipment.current_lng and shipment.updated_at:
            dist = haversine(shipment.current_lng, shipment.current_lat, new_lng, new_lat)
            time_delta = (datetime.now() - shipment.updated_at).total_seconds() / 3600 # hours
            
            if time_delta > 0:
                speed = dist / time_delta
                if speed > SecurityService.MAX_SPEED_KMPH:
                    anomaly = AnomalyLog(
                        shipment_id=shipment.id,
                        type="velocity_anomaly",
                        description=f"Impossible travel detected: {speed:.1f} km/h (Limit: {SecurityService.MAX_SPEED_KMPH} km/h)",
                        severity="high",
                        location_context={"lat": new_lat, "lng": new_lng, "speed": speed}
                    )
                    db.add(anomaly)
                    anomalies.append(anomaly)
        
        return anomalies
