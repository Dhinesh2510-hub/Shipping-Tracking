from .celery_app import celery_app
from ..database import SessionLocal
from ..models import models
from ..services.notification_service import NotificationService
from datetime import datetime
import math

def calculate_distance(lat1, lon1, lat2, lon2):
    """Calculate distance between two coordinates in km"""
    if not all([lat1, lon1, lat2, lon2]):
        return None
    R = 6371  # Earth's radius in km
    dLat = (lat2 - lat1) * math.pi / 180
    dLon = (lon2 - lon1) * math.pi / 180
    a = math.sin(dLat / 2) * math.sin(dLat / 2) + \
        math.cos(lat1 * math.pi / 180) * math.cos(lat2 * math.pi / 180) * \
        math.sin(dLon / 2) * math.sin(dLon / 2)
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return round(R * c, 1)

def get_nearest_city(current_lat, current_lng):
    """Find nearest city to current coordinates"""
    cities = {
        "Chennai, TN": (13.0827, 80.2707),
        "Bangalore, IN": (12.9716, 77.5946),
        "Mumbai, IN": (19.0760, 72.8777),
        "Delhi, IN": (28.6139, 77.2090),
        "Hyderabad, IN": (17.3850, 78.4867),
        "Salem, TN": (11.6643, 78.1460),
        "Memphis, TN": (35.1495, -90.0490),
        "New York, NY": (40.7128, -74.0060)
    }
    
    min_distance = float('inf')
    nearest = 'Strategic Hub'
    
    for city_name, (lat, lng) in cities.items():
        dist = calculate_distance(current_lat, current_lng, lat, lng)
        if dist and dist < min_distance:
            min_distance = dist
            nearest = city_name
    
    return nearest if min_distance < 50 else f"Near {nearest}"

def format_delivery_time_remaining(estimated_delivery):
    """Format remaining time to delivery"""
    if not estimated_delivery:
        return "N/A"
    
    now = datetime.utcnow()
    if estimated_delivery.tzinfo:
        now = datetime.now(estimated_delivery.tzinfo)
    
    diff = estimated_delivery - now
    total_seconds = diff.total_seconds()
    
    if total_seconds < 0:
        hours_late = abs(total_seconds) / 3600
        if hours_late > 24:
            return f"Overdue by {int(hours_late // 24)}+ days"
        else:
            return f"Overdue by {int(hours_late)} hours"
    else:
        hours_left = total_seconds / 3600
        if hours_left < 1:
            return "Delivery today"
        elif hours_left < 24:
            return f"{int(hours_left)} hours left"
        else:
            days_left = hours_left / 24
            return f"{int(days_left)} days left"

def calculate_progress(origin_lat, origin_lng, dest_lat, dest_lng, current_lat, current_lng):
    """Calculate percentage progress of shipment"""
    if not all([origin_lat, origin_lng, dest_lat, dest_lng, current_lat, current_lng]):
        return None
    
    total_dist = calculate_distance(origin_lat, origin_lng, dest_lat, dest_lng)
    remaining_dist = calculate_distance(current_lat, current_lng, dest_lat, dest_lng)
    
    if total_dist and total_dist > 0:
        progress = round((1 - (remaining_dist / total_dist)) * 100)
        return min(100, max(0, progress))
    return None

@celery_app.task
def send_shipment_notification(shipment_id: str):
    db = SessionLocal()
    try:
        if isinstance(shipment_id, str):
            import uuid
            shipment_id = uuid.UUID(shipment_id)
            
        shipment = db.query(models.Shipment).filter(models.Shipment.id == shipment_id).first()
        if not shipment:
            return

        # Prepare messages based on status
        status = shipment.status.lower()
        
        # Get latest event for location
        latest_event = db.query(models.ShipmentEvent)\
            .filter(models.ShipmentEvent.shipment_id == shipment.id)\
            .order_by(models.ShipmentEvent.timestamp.desc())\
            .first()
        
        # Calculate useful metrics
        current_city = "In Transit"
        if shipment.current_lat and shipment.current_lng:
            current_city = get_nearest_city(shipment.current_lat, shipment.current_lng)
        
        location_str = f" at {latest_event.location}" if latest_event and latest_event.location else f" ({current_city})"
        delivery_time_left = format_delivery_time_remaining(shipment.estimated_delivery)
        progress = calculate_progress(
            shipment.origin_lat, shipment.origin_lng,
            shipment.destination_lat, shipment.destination_lng,
            shipment.current_lat, shipment.current_lng
        )
        
        tracking_url = f"http://localhost:5173/dashboard/shipments/{shipment.tracking_number}"
        
        title = f"📦 Shipment Update: {shipment.tracking_number}"
        
        # Build detailed message with current status
        if "delivered" in status:
            message = f"✅ Great news! Your shipment {shipment.tracking_number} has been delivered successfully to {shipment.destination}. Thank you for choosing TrackPort!"
        elif "out_for_delivery" in status or "out for delivery" in status:
            message = f"🚚 Your shipment {shipment.tracking_number} is out for delivery today in {current_city}!\n\nExpected delivery: {delivery_time_left}\nDestination: {shipment.destination}\n\nPlease ensure someone is available."
        elif "picked_up" in status:
            message = f"📍 Your shipment {shipment.tracking_number} has been picked up from {shipment.origin}!\n\nCurrent location: {current_city}\nEstimated delivery: {delivery_time_left}\n\nYour package is on its way to {shipment.destination}."
        elif "in_transit" in status:
            progress_bar = ""
            if progress is not None:
                filled = int(progress / 10)
                empty = 10 - filled
                progress_bar = f"\nProgress: {'█' * filled}{'░' * empty} {progress}%"
            message = f"🚁 Your shipment {shipment.tracking_number} is in transit!\n\nCurrent location: {current_city}\nDelivery estimate: {delivery_time_left}\nDestination: {shipment.destination}{progress_bar}"
        elif "delayed" in status:
            message = f"⚠️ Alert: Your shipment {shipment.tracking_number} is experiencing a delay.\n\nCurrent location: {current_city}\nEstimated delivery: {delivery_time_left}\n\nWe are working hard to get it to you. Your patience is appreciated!"
        else:
            message = f"📦 Update on shipment {shipment.tracking_number}: Status is now {status.replace('_', ' ')}{location_str}.\nEstimated delivery: {delivery_time_left}"

        # Add live tracking info to all non-delivered messages
        if "delivered" not in status:
            message += f"\n\n🔗 Track live: {tracking_url}"
        
        # 1. Save to database (Platform Notification)
        notif = models.Notification(
            user_id=shipment.user_id,
            shipment_id=shipment.id,
            title=title,
            message=message,
            type="in_app"
        )
        db.add(notif)
        db.commit()

        # 2. Send via external channels
        service = NotificationService()
        
        # Target Customer Email with HTML template
        email_target = shipment.customer_email or (shipment.user.email if shipment.user else None)
        if email_target:
            html_email = service.get_notification_email_template(
                shipment_tracking=shipment.tracking_number,
                status=status,
                origin=shipment.origin or "Storage Hub",
                destination=shipment.destination or "Delivery Point",
                current_location=current_city,
                delivery_time_left=delivery_time_left,
                message=message,
                tracking_url=tracking_url
            )
            service.send_email(email_target, title, message, html_email)
        
        # Target Customer Push
        service.send_push(str(shipment.user_id), title, message)
        
        # Target Customer WhatsApp
        phone_target = shipment.customer_phone
        if phone_target:
            service.send_whatsapp(phone_target, f"TrackPort Intelligence: {message}")
        
    finally:
        db.close()
