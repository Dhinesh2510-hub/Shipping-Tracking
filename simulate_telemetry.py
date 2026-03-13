"""
Live Telemetry Simulator for Shipping Tracking Platform.
Updates shipment coordinates in real-time and broadcasts via Redis/WebSockets.

Run as: .\.venv\Scripts\python.exe simulate_telemetry.py
"""

import sys
import os
import time
import json
import random
from datetime import datetime

# Add backend to sys.path
sys.path.append(os.path.join(os.getcwd(), 'backend'))

# Force absolute path for SQLite
db_path = os.path.join(os.getcwd(), 'backend', 'shipping.db')
os.environ["DATABASE_URL"] = f"sqlite:///{db_path}"

from app.database import SessionLocal
from app.models import models
from app.config import settings
import redis

# Expansion of fallback coords (matching shipment_tasks.py)
COORDS = {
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
    "Mumbai, IN": {"lat": 19.0760, "lng": 72.8777},
    "Delhi, IN": {"lat": 28.6139, "lng": 77.2090},
    "Bangalore, IN": {"lat": 12.9716, "lng": 77.5946},
    "Hyderabad, IN": {"lat": 17.3850, "lng": 78.4867},
    "New York, NY": {"lat": 40.7128, "lng": -74.0060},
    "Memphis, TN": {"lat": 35.1495, "lng": -90.0490},
}

def run_simulation():
    print("🚀 Starting Live Telemetry Simulator...")
    # No longer using Redis directly, using Backend API instead

    while True:
        db = SessionLocal()
        try:
            # 1. Fetch active shipments
            active_shipments = db.query(models.Shipment).filter(
                models.Shipment.status.in_(["in_transit", "picked_up"]),
                models.Shipment.is_deleted == False
            ).all()

            if not active_shipments:
                print("💤 No active 'In Transit' shipments found. Waiting...")
                time.sleep(10)
                continue

            for ship in active_shipments:
                # 2. Ensure coords exist (Backfill if missing)
                dirty = False
                if not ship.origin_lat or not ship.origin_lng:
                    o_coords = COORDS.get(ship.origin)
                    if o_coords:
                        ship.origin_lat, ship.origin_lng = o_coords["lat"], o_coords["lng"]
                        dirty = True
                        print(f"📍 Backfilled origin for {ship.tracking_number}: {ship.origin}")
                
                if not ship.destination_lat or not ship.destination_lng:
                    d_coords = COORDS.get(ship.destination)
                    if d_coords:
                        ship.destination_lat, ship.destination_lng = d_coords["lat"], d_coords["lng"]
                        dirty = True
                        print(f"📍 Backfilled destination for {ship.tracking_number}: {ship.destination}")

                if not ship.origin_lat or not ship.destination_lat:
                    # Try to geocode if fallback fails (simple mock for now)
                    continue 

                # 3. Simulate Movement
                if not ship.current_lat or not ship.current_lng:
                    ship.current_lat, ship.current_lng = ship.origin_lat, ship.origin_lng
                    dirty = True

                # Step size: 2% of total distance per tick for visible movement
                step_lat = (ship.destination_lat - ship.current_lat) * 0.05
                step_lng = (ship.destination_lng - ship.current_lng) * 0.05
                
                # Check if reached destination
                if abs(ship.destination_lat - ship.current_lat) < 0.005 and abs(ship.destination_lng - ship.current_lng) < 0.005:
                    print(f"🏁 {ship.tracking_number} has reached destination.")
                    ship.status = "delivered"
                    ship.current_lat, ship.current_lng = ship.destination_lat, ship.destination_lng
                else:
                    ship.current_lat += step_lat
                    ship.current_lng += step_lng
                
                dirty = True

                if dirty:
                    db.commit()
                    
                    # 4. Broadcast via Backend API (instead of Redis)
                    update_msg = {
                        "type": "shipment_update",
                        "user_id": str(ship.user_id),
                        "shipment_id": str(ship.id),
                        "status": ship.status,
                        "tracking_number": ship.tracking_number,
                        "current_location": {
                            "lat": ship.current_lat,
                            "lng": ship.current_lng
                        }
                    }
                    try:
                        import requests
                        # [ADVANCED FEATURE] Inject Anomaly logic
                        # If tracking number matches, jump coordinates to trigger security alert
                        if ship.tracking_number == "ANOMALY_TEST":
                            ship.current_lat += 2.0
                            ship.current_lng += 2.0
                            update_msg["current_location"]["lat"] = ship.current_lat
                            update_msg["current_location"]["lng"] = ship.current_lng
                            print(f"⚠️ [ANOMALY TEST] Injecting coordinate jump for {ship.tracking_number}")

                        resp = requests.post(
                            f"http://127.0.0.1:8000/ws/broadcast/{ship.user_id}",
                            json=update_msg,
                            timeout=1
                        )
                        if resp.status_code == 200:
                            print(f"🛰️ Broadcasted {ship.tracking_number}: [{ship.current_lat:.4f}, {ship.current_lng:.4f}]")
                        else:
                            print(f"⚠️ Broadcast failed: {resp.status_code}")
                    except Exception as e:
                        print(f"❌ Broadcast error: {e}")

            db.commit()
        except Exception as e:
            print(f"❌ Simulation Error: {e}")
        finally:
            db.close()
        
        time.sleep(3) # Move every 3 seconds for smooth visualization

if __name__ == "__main__":
    run_simulation()
