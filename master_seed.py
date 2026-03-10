"""
Master seed script to initialize the database with an admin user, providers, and sample data.
Run from project root: .\.venv\Scripts\python.exe master_seed.py
"""

import sys, os
from datetime import datetime, timedelta
import uuid

# Add backend to sys.path
sys.path.append(os.path.join(os.getcwd(), 'backend'))

# Force absolute path for SQLite
db_path = os.path.join(os.getcwd(), 'backend', 'shipping.db')
os.environ["DATABASE_URL"] = f"sqlite:///{db_path}"

from app.database import SessionLocal, engine, Base
from app.models.models import User, CourierProvider, Shipment, ShipmentStatusEnum, ShipmentEvent
from app.core.security import get_password_hash

# Ensure tables are created
Base.metadata.create_all(bind=engine)

db = SessionLocal()

def seed_admin():
    email = "admin@trackport.com"
    if not db.query(User).filter(User.email == email).first():
        admin = User(
            email=email,
            hashed_password=get_password_hash("Admin@123"),
            full_name="Admin User",
            role="admin",
            is_active=True,
        )
        db.add(admin)
        db.commit()
        print(f"✅ Admin created: {email} / Admin@123")
    else:
        print("ℹ️ Admin already exists.")

def seed_providers():
    providers = [
        {"name": "FedEx", "code": "FEDEX"},
        {"name": "Delhivery", "code": "DELHIVERY"},
        {"name": "BlueDart", "code": "BLUEDART"},
        {"name": "DTDC", "code": "DTDC"},
        {"name": "India Post", "code": "INDIAPOST"}
    ]
    for p in providers:
        if not db.query(CourierProvider).filter(CourierProvider.code == p["code"]).first():
            db.add(CourierProvider(name=p["name"], code=p["code"], is_active=True))
            print(f"✅ Provider added: {p['name']}")
    db.commit()

def seed_shipments():
    user = db.query(User).first()
    providers = {p.code: p for p in db.query(CourierProvider).all()}
    
    samples = [
        {"tn": "TRK-NYC-7782", "pc": "FEDEX", "pid": "PREMIUM-GLASS", "o": "New York, NY", "d": "Memphis, TN", "s": "in_transit"},
        {"tn": "DLV-BOM-9901", "pc": "DELHIVERY", "pid": "ELECTRONICS", "o": "Mumbai, IN", "d": "Delhi, IN", "s": "picked_up"},
    ]
    
    for s in samples:
        if not db.query(Shipment).filter(Shipment.tracking_number == s["tn"]).first():
            ship = Shipment(
                tracking_number=s["tn"],
                provider_id=providers[s["pc"]].id,
                user_id=user.id,
                status=s["s"],
                product_id=s["pid"],
                origin=s["o"],
                destination=s["d"],
                ordered_at=datetime.now() - timedelta(days=2),
                estimated_delivery=datetime.now() + timedelta(days=3)
            )
            db.add(ship)
            db.commit()
            db.refresh(ship)
            # Add event
            db.add(ShipmentEvent(
                shipment_id=ship.id,
                status=s["s"],
                location=s["o"],
                description=f"Initial seed status: {s['s']}",
                timestamp=datetime.now() - timedelta(hours=5)
            ))
            db.commit()
            print(f"✅ Shipment added: {s['tn']}")

if __name__ == "__main__":
    try:
        seed_admin()
        seed_providers()
        seed_shipments()
        print("\n🎉 Seeding complete!")
    finally:
        db.close()
