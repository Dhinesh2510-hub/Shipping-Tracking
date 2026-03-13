from .celery_app import celery_app
from ..database import SessionLocal
from ..models import models
from ..adapters.factory import AdapterFactory
from ..config import settings
from ..services.blockchain_service import BlockchainService
from ..services.telemetry_service import TelemetryService
import redis
import json

redis_client = redis.from_url(settings.REDIS_URL)

@celery_app.task
def poll_all_shipments():
    db = SessionLocal()
    try:
        # Get active shipments that are not delivered/cancelled
        active_shipments = db.query(models.Shipment).filter(
            models.Shipment.status.notin_([
                models.ShipmentStatusEnum.DELIVERED,
                models.ShipmentStatusEnum.CANCELLED
            ]),
            models.Shipment.is_deleted == False
        ).all()

        for shipment in active_shipments:
            poll_shipment_status.delay(shipment.id)
    finally:
        db.close()

from ..services.geocoding_service import geocoder
from datetime import datetime

FALLBACK_COORDS = {
    # Tamil Nadu
    "Chennai, TN": {"lat": 13.0827, "lng": 80.2707},
    "Coimbatore, TN": {"lat": 11.0168, "lng": 76.9558},
    "Madurai, TN": {"lat": 9.9252, "lng": 78.1198},
    "Salem, TN": {"lat": 11.6643, "lng": 78.1460},
    "Trichy, TN": {"lat": 10.7905, "lng": 78.7047},
    "Erode, TN": {"lat": 11.3410, "lng": 77.7172},
    "Tiruppur, TN": {"lat": 11.1085, "lng": 77.3411},
    "Vellore, TN": {"lat": 12.9165, "lng": 79.1325},
    "Thoothukudi, TN": {"lat": 8.7642, "lng": 78.1348},
    "Nagercoil, TN": {"lat": 8.1831, "lng": 77.4119},
    "Thanjavur, TN": {"lat": 10.7870, "lng": 79.1378},
    "Dindigul, TN": {"lat": 10.3673, "lng": 77.9803},
    # Major India Cities
    "Mumbai, IN": {"lat": 19.0760, "lng": 72.8777},
    "Delhi, IN": {"lat": 28.6139, "lng": 77.2090},
    "Bangalore, IN": {"lat": 12.9716, "lng": 77.5946},
    "Hyderabad, IN": {"lat": 17.3850, "lng": 78.4867},
    "Ahmedabad, IN": {"lat": 23.0225, "lng": 72.5714},
    "Kolkata, IN": {"lat": 22.5726, "lng": 88.3639},
    "Pune, IN": {"lat": 18.5204, "lng": 73.8567},
    "Lucknow, IN": {"lat": 26.8467, "lng": 80.9462},
}

@celery_app.task
def poll_shipment_status(shipment_id: str):
    db = SessionLocal()
    try:
        shipment = db.query(models.Shipment).filter(models.Shipment.id == shipment_id).first()
        if not shipment:
            return

        # 1. Ensure Geocoding for Origin/Destination
        if shipment.origin and (not shipment.origin_lat or not shipment.origin_lng):
            coords = geocoder.get_coordinates(shipment.origin)
            if not coords:
                coords = FALLBACK_COORDS.get(shipment.origin)
            
            if coords:
                shipment.origin_lat, shipment.origin_lng = coords["lat"], coords["lng"]
        
        if shipment.destination and (not shipment.destination_lat or not shipment.destination_lng):
            coords = geocoder.get_coordinates(shipment.destination)
            if not coords:
                coords = FALLBACK_COORDS.get(shipment.destination)
                
            if coords:
                shipment.destination_lat, shipment.destination_lng = coords["lat"], coords["lng"]

        # 2. Update Status via Adapter
        provider = db.query(models.CourierProvider).filter(models.CourierProvider.id == shipment.provider_id).first()
        adapter = AdapterFactory.get_adapter(provider.code)
        tracking_data = adapter.track_shipment(shipment.tracking_number)
        
        old_status = shipment.status
        new_status = tracking_data["status"]
        
        # Always update current location if in transit
        if new_status == models.ShipmentStatusEnum.IN_TRANSIT and shipment.origin_lat and shipment.destination_lat:
            # If current location is missing, initialize it to origin
            if not shipment.current_lat or not shipment.current_lng:
                shipment.current_lat, shipment.current_lng = shipment.origin_lat, shipment.origin_lng
            
            # Progress simulation: move 5% closer to destination each poll
            # (With a 30s poll, it completes the journey in ~10 mins)
            delta_lat = shipment.destination_lat - shipment.current_lat
            delta_lng = shipment.destination_lng - shipment.current_lng
            
            # Add a small amount of "jitter" to make it look more real if desired, 
            # but for now keep it simple and smooth.
            shipment.current_lat += delta_lat * 0.05
            shipment.current_lng += delta_lng * 0.05
        
        elif new_status == models.ShipmentStatusEnum.DELIVERED:
            shipment.current_lat, shipment.current_lng = shipment.destination_lat, shipment.destination_lng

        if old_status != new_status:
            shipment.status = new_status
            if tracking_data.get("estimated_delivery"):
                shipment.estimated_delivery = tracking_data["estimated_delivery"]
            
            new_event = models.ShipmentEvent(
                shipment_id=shipment.id,
                status=new_status,
                location=tracking_data.get("location"),
                description=f"Status updated: {new_status}"
            )
            db.add(new_event)
        
        db.commit()

        # 3. Generate IoT telemetry and persist as a time-series record
        telemetry = TelemetryService.generate_sensor_reading(shipment)
        TelemetryService.record_telemetry(db, shipment, telemetry)

        # 4. Add immutable blockchain-style record for audit & tamper-proof tracking
        try:
            BlockchainService.add_record(
                db,
                str(shipment.id),
                {
                    "status": shipment.status,
                    "location": {
                        "lat": shipment.current_lat,
                        "lng": shipment.current_lng,
                    },
                    "estimated_delivery": shipment.estimated_delivery.isoformat() if shipment.estimated_delivery else None,
                    "telemetry": telemetry,
                    "event": {
                        "status": new_status,
                        "location": tracking_data.get("location"),
                        "description": tracking_data.get("description"),
                    }
                }
            )
        except Exception:
            # On failure, do not interrupt shipment polling; log if necessary
            pass

        # 5. Cache the latest shipment snapshot for faster lookups
        cache_key = f"shipment:{shipment.id}"
        cache_key_tracking = f"shipment:tracking:{shipment.tracking_number}"
        try:
            cache_payload = {
                "id": str(shipment.id),
                "tracking_number": shipment.tracking_number,
                "status": shipment.status,
                "current_lat": shipment.current_lat,
                "current_lng": shipment.current_lng,
                "estimated_delivery": shipment.estimated_delivery.isoformat() if shipment.estimated_delivery else None,
                "predicted_delivery": shipment.predicted_delivery.isoformat() if getattr(shipment, "predicted_delivery", None) else None,
                "delay_risk_score": getattr(shipment, "delay_risk_score", None),
                "delay_reason": getattr(shipment, "delay_reason", None),
                "telemetry": telemetry,
            }
            redis_client.set(cache_key, json.dumps(cache_payload), ex=90)
            redis_client.set(cache_key_tracking, json.dumps(cache_payload), ex=90)
        except Exception:
            pass

        # 6. Broadcast Update (including coordinates + telemetry)
        update_msg = {
            "type": "shipment_update",
            "user_id": str(shipment.user_id),
            "shipment_id": str(shipment.id),
            "status": shipment.status,
            "tracking_number": shipment.tracking_number,
            "current_location": {
                "lat": shipment.current_lat,
                "lng": shipment.current_lng
            } if shipment.current_lat else None,
            "telemetry": telemetry,
        }
        redis_client.publish("shipment_updates", json.dumps(update_msg))
        
        if old_status != new_status:
            from .notification_tasks import send_shipment_notification
            send_shipment_notification.delay(shipment.id)
            
    finally:
        db.close()
