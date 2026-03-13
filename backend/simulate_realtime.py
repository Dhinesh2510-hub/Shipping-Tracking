import time
import random
import os
import sys
import uuid
import json
import math
from datetime import datetime
from sqlalchemy import create_engine, text
from app.services.notification_service import NotificationService
from app.config import settings

# Add backend to path
sys.path.append(os.getcwd())

def get_nearest_town(lat, lng):
    """Local map of major Indian transit hubs on key routes."""
    hubs = [
        {"name": "Chennai Gateway", "lat": 13.0827, "lng": 80.2707},
        {"name": "Nellore Bypass", "lat": 14.4426, "lng": 79.9865},
        {"name": "Ongole Hub", "lat": 15.5057, "lng": 80.0499},
        {"name": "Vijayawada Central", "lat": 16.5062, "lng": 80.6480},
        {"name": "Hyderabad Logistics Park", "lat": 17.3850, "lng": 78.4867},
        {"name": "Nirmal Toll", "lat": 19.0964, "lng": 78.3414},
        {"name": "Nagpur National Hub", "lat": 21.1458, "lng": 79.0882},
        {"name": "Sagar Transit", "lat": 23.8388, "lng": 78.7378},
        {"name": "Jhansi Junction", "lat": 25.4484, "lng": 78.5685},
        {"name": "Gwalior Bypass", "lat": 26.2183, "lng": 78.1828},
        {"name": "Agra Expressway", "lat": 27.1767, "lng": 78.0081},
        {"name": "Mathura Point", "lat": 27.4924, "lng": 77.6737},
        {"name": "Delhi National Hub", "lat": 28.6139, "lng": 77.2090},
        {"name": "Solapur Hub", "lat": 17.6599, "lng": 75.9064},
        {"name": "Pune Logistics Center", "lat": 18.5204, "lng": 73.8567},
        {"name": "Mumbai Gateway", "lat": 19.0760, "lng": 72.8777},
        {"name": "Anantapur Hub", "lat": 14.6819, "lng": 77.6006},
        {"name": "Kurnool Gateway", "lat": 15.8281, "lng": 78.0373},
    ]
    
    def dist(h):
        return math.sqrt((h["lat"]-lat)**2 + (h["lng"]-lng)**2)
    
    nearest = min(hubs, key=dist)
    if dist(nearest) < 1.5:
        return nearest["name"]
    return "National Highway"

def get_road_waypoints(lat1, lng1, lat2, lng2, steps=60):
    """Generate many realistic road-like waypoints for smooth 'running' movement."""
    waypoints = []
    # Distort the path to follow NH routes roughly (Bezier-like)
    mid_lat = (lat1 + lat2) / 2 + random.uniform(-1, 1)
    mid_lng = (lng1 + lng2) / 2 + random.uniform(-1, 1)
    
    for i in range(steps + 1):
        t = i / steps
        # Quadratic Bezier for curved highway paths
        lat = (1-t)**2 * lat1 + 2*(1-t)*t * mid_lat + t**2 * lat2
        lng = (1-t)**2 * lng1 + 2*(1-t)*t * mid_lng + t**2 * lng2
        
        # Micro-deviations for local road jitter
        lat += math.sin(t * 20) * 0.02
        lng += math.cos(t * 15) * 0.02
            
        waypoints.append((round(lat, 6), round(lng, 6)))
    return waypoints

def simulate_tracking(tracking_number="IND-DEL-3003"):
    url = settings.DATABASE_URL
    engine = create_engine(url)
    notifier = NotificationService()
    
    print(f"📡 INITIALIZING HYPER-REALISTIC LOGISTICS ENGINE...")
    print(f"🔍 Target Vector: {tracking_number}")

    try:
        with engine.connect() as conn:
            # 1. Fetch Shipment & Provider Info
            q = text("""
                SELECT s.id, s.origin, s.destination, 
                       COALESCE(s.origin_lat, 13.0827) as olat, COALESCE(s.origin_lng, 80.2707) as olng,
                       COALESCE(s.destination_lat, 19.0760) as dlat, COALESCE(s.destination_lng, 72.8777) as dlng,
                       p.name as provider_name
                FROM shipments s 
                JOIN courier_providers p ON s.provider_id = p.id 
                WHERE s.tracking_number = :tn
            """)
            shipment = conn.execute(q, {"tn": tracking_number}).first()
            
            if not shipment:
                print(f"❌ Error: Shipment {tracking_number} not found.")
                return

            sid, origin, dest, olat, olng, dlat, dlng, provider = shipment
            target_email = "jaanudk.977@gmail.com"
            dashboard_url = f"http://{settings.MOBILE_SCAN_HOST}:{settings.MOBILE_SCAN_PORT}/dashboard/shipments/{tracking_number}"
            
            # 2. Generate High-Fi Path
            road_path = get_road_waypoints(olat, olng, dlat, dlng)
            
            print(f"📦 Manifest: {origin} -> {dest}")
            print(f"🏢 Operator: {provider}")
            print(f"⏱️ Schedule: Real-Time Dynamic Flow")
            print("-" * 64)

            # Update Polyline for Dashboard
            conn.execute(text("UPDATE shipments SET optimized_polyline = :poly WHERE id = :sid"), 
                         {"poly": json.dumps(road_path), "sid": sid})
            conn.commit()

            # 🚛 START TRANSIT
            for i, (lat, lng) in enumerate(road_path):
                town = get_nearest_town(lat, lng)
                p = i / len(road_path)
                
                # Dynamic Logic
                if i == 0:
                    status = "PICKED_UP"
                    loc = f"{provider} - {origin} Gateway"
                    desc = f"Electronic data received. Shipment collected by {provider} Ground Team."
                elif i == len(road_path) - 1:
                    status = "DELIVERED"
                    loc = f"{dest} Residence"
                    desc = f"Handed over to recipient. Final sign-off complete at {town}."
                elif i == len(road_path) - 2:
                    status = "OUT_FOR_DELIVERY"
                    loc = f"{provider} - {town} Facility"
                    desc = "Out with delivery courier. Expected by end of day."
                elif i % 15 == 0:
                    status = "IN_TRANSIT"
                    loc = f"{provider} - {town} Cross-Dock"
                    desc = f"Arrival at strategic hub. Package being sorted for the next segment."
                else:
                    status = "IN_TRANSIT"
                    loc = f"NH-Highway near {town}"
                    desc = f"Package in transit. Vehicle maintaining cruising speed of 65km/h."

                print(f"📡 [{datetime.now().strftime('%H:%M:%S')}] {status} | Location: {loc}")
                
                # 1. Database Updates
                new_event_id = str(uuid.uuid4())
                
                # Only log major events to timeline, but update live position constantly
                if i % 10 == 0 or status in ["PICKED_UP", "DELIVERED", "OUT_FOR_DELIVERY"]:
                    conn.execute(text("""
                        INSERT INTO shipment_events (id, shipment_id, status, location, description, timestamp)
                        VALUES (:id, :sid, :status, :loc, :desc, :now)
                    """), {
                        "id": new_event_id, "sid": sid, "status": status, "loc": loc, "desc": desc, "now": datetime.now()
                    })
                
                # 2. Live Telemetry & IoT Sensor Updates
                # Simulate realistic sensor fluctuations
                temp = round(22.5 + math.sin(i/5) * 1.5, 1) # Oscillate around 22.5C
                humidity = round(45 + math.cos(i/8) * 5, 1) # Oscillate around 45%
                battery = max(0, round(98 - (i/len(road_path)) * 15, 1)) # Drain from 98% down to 83%
                
                conn.execute(text("""
                    UPDATE shipments 
                    SET status = :status, current_lat = :lat, current_lng = :lng, updated_at = :now 
                    WHERE id = :sid
                """), {"status": status, "lat": lat, "lng": lng, "now": datetime.now(), "sid": sid})

                # Insert into telemetry history
                conn.execute(text("""
                    INSERT INTO shipment_telemetry (id, shipment_id, temperature_c, humidity_percent, battery_percent, status_code, timestamp)
                    VALUES (:tid, :sid, :temp, :hum, :bat, 'ACTIVE', :now)
                """), {
                    "tid": str(uuid.uuid4()), "sid": sid, "temp": temp, "hum": humidity, "bat": battery, "now": datetime.now()
                })
                
                conn.commit()

                # 3. Email Notifications (Adaptive Frequency)
                if i == 0 or i == len(road_path)-1 or i == int(len(road_path)/2):
                    subject = f"🚛 LIVE INTEL: {tracking_number} at {town}"
                    html = notifier.get_notification_email_template(
                        shipment_tracking=tracking_number,
                        status=status,
                        origin=origin,
                        destination=dest,
                        current_location=loc,
                        delivery_time_left=f"{int((1-p)*12)} Hours" if i < len(road_path)-1 else "Completed",
                        message=f"**Current Status:** {desc}\n\n**Position:** Lat {lat}, Lng {lng}\n\nOur intelligent logistics engine is tracking this package with meter-perfect precision.",
                        tracking_url=dashboard_url
                    )
                    notifier.send_email(target_email, subject, desc, html)
                    print(f"📧 Notification pushed to {target_email}")

                # 3. Variable Wait Times (Simulating Real-World Flow)
                if i < len(road_path) - 1:
                    # Slower when at Hubs (i%15 == 0), faster on highways
                    wait_sec = 15 if i % 15 == 0 else 8
                    
                    # Random "Traffic" jitter
                    wait_sec += random.randint(-2, 3) 
                    
                    time.sleep(max(1, wait_sec))

        print("\n" + "="*64)
        print(f"✅ HYPER-REALISTIC SIMULATION CONCLUDED.")

    except Exception as e:
        print(f"❌ Critical Component Failure: {e}")

if __name__ == "__main__":
    simulate_tracking()
