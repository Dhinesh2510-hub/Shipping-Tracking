"""
Add diverse Indian shipment data to the local database.
Run from project root: .\.venv\Scripts\python.exe seed_india_data.py
"""

import sys, os
from datetime import datetime, timedelta
import random

# Add backend to sys.path
sys.path.append(os.path.join(os.getcwd(), 'backend'))

# Force absolute path for SQLite
db_path = os.path.join(os.getcwd(), 'backend', 'shipping.db')
os.environ["DATABASE_URL"] = f"sqlite:///{db_path}"

from app.database import SessionLocal, engine, Base
from app.models.models import User, CourierProvider, Shipment, ShipmentEvent

db = SessionLocal()

def seed_india_shipments():
    user = db.query(User).filter(User.role == "admin").first()
    if not user:
        user = db.query(User).first()
    
    providers = {p.code: p for p in db.query(CourierProvider).all()}
    
    india_samples = [
        {"tn": "DLV-MAA-1001", "pc": "DELHIVERY", "pid": "SMARTPHONE-Z1", "o": "Chennai, TN", "d": "Bangalore, IN", "s": "in_transit", "lat": 12.9716, "lng": 77.5946},
        {"tn": "BLU-BOM-2002", "pc": "BLUEDART", "pid": "LAPTOP-X5", "o": "Mumbai, IN", "d": "Hyderabad, IN", "s": "picked_up", "lat": 18.5204, "lng": 73.8567},
        {"tn": "IND-DEL-3003", "pc": "INDIAPOST", "pid": "DOCS-LEGAL", "o": "Delhi, IN", "d": "Madurai, TN", "s": "ordered", "lat": 28.6139, "lng": 77.2090},
        {"tn": "DTD-CBE-4004", "pc": "DTDC", "pid": "TEXTILES-KRP", "o": "Coimbatore, TN", "d": "Chennai, TN", "s": "delivered", "lat": 13.0827, "lng": 80.2707},
        {"tn": "DLV-HYD-5005", "pc": "DELHIVERY", "pid": "PHARMA-COOL", "o": "Hyderabad, IN", "d": "Mumbai, IN", "s": "in_transit", "lat": 19.0760, "lng": 72.8777},
        {"tn": "IND-TRZ-6006", "pc": "INDIAPOST", "pid": "AGRICULTURE-X", "o": "Trichy, TN", "d": "Salem, TN", "s": "picked_up", "lat": 10.7905, "lng": 78.7047},
    ]
    
    for s in india_samples:
        if not db.query(Shipment).filter(Shipment.tracking_number == s["tn"]).first():
            ship = Shipment(
                tracking_number=s["tn"],
                provider_id=providers[s["pc"]].id,
                user_id=user.id,
                status=s["s"],
                product_id=s["pid"],
                origin=s["o"],
                destination=s["d"],
                current_lat=s.get("lat"),
                current_lng=s.get("lng"),
                ordered_at=datetime.now() - timedelta(days=random.randint(1, 5)),
                estimated_delivery=datetime.now() + timedelta(days=random.randint(2, 7))
            )
            db.add(ship)
            db.commit()
            db.refresh(ship)
            
            # Add historical event
            db.add(ShipmentEvent(
                shipment_id=ship.id,
                status="ordered",
                location=s["o"],
                description="Shipment information received",
                timestamp=ship.ordered_at
            ))
            
            if s["s"] != "ordered":
                db.add(ShipmentEvent(
                    shipment_id=ship.id,
                    status=s["s"],
                    location=s["o"] if s["s"] == "picked_up" else s["d"],
                    description=f"Status updated to {s['s']}",
                    timestamp=datetime.now() - timedelta(hours=random.randint(1, 10))
                ))
                
            db.commit()
            print(f"✅ India Shipment added: {s['tn']}")
        else:
            print(f"ℹ️ Shipment {s['tn']} already exists.")

if __name__ == "__main__":
    try:
        seed_india_shipments()
        print("\n🎉 India data seeding complete!")
    finally:
        db.close()
