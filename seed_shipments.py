import os
import sys
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime, timedelta
import uuid

# Adjust path to import models and settings
sys.path.append(os.path.join(os.getcwd(), 'backend'))

try:
    from app.models.models import User, CourierProvider, Shipment, ShipmentEvent, ShipmentStatusEnum
    from app.config import settings
except ImportError:
    print("Trying alternative import path...")
    sys.path.append(os.getcwd())
    from backend.app.models.models import User, CourierProvider, Shipment, ShipmentEvent, ShipmentStatusEnum
    from backend.app.config import settings

# Use the SQLAlchemy URL from settings which handles the SQLite fallback
engine = create_engine(settings.SQLALCHEMY_DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def seed_data():
    db = SessionLocal()
    try:
        # 1. Get or create a default user
        user = db.query(User).first()
        if not user:
            print("No user found. Please register a user via the UI first.")
            return

        # 2. Get providers
        providers = db.query(CourierProvider).all()
        if not providers:
            print("No courier providers found. Ensure migrations and initial data are loaded.")
            return
        
        provider_map = {p.code: p for p in providers}

        # 3. Sample Shipments
        sample_shipments = [
            {
                "tracking_number": "TRK-NYC-7782",
                "provider_code": "FEDEX",
                "product_id": "PREMIUM-GLASS-01",
                "origin": "Chennai, TN",
                "destination": "Coimbatore, TN",
                "customer_email": "alice@example.com",
                "customer_phone": "+1-555-0101",
                "status": ShipmentStatusEnum.IN_TRANSIT
            },
            {
                "tracking_number": "DLV-BOM-9901",
                "provider_code": "DELHIVERY",
                "product_id": "ECO-PACK-V2",
                "origin": "Madurai, TN",
                "destination": "Trichy, TN",
                "customer_email": "bob@example.com",
                "customer_phone": "+91-9876543210",
                "status": ShipmentStatusEnum.PICKED_UP
            },
            {
                "tracking_number": "BD-BLR-4432",
                "provider_code": "BLUEDART",
                "product_id": "TECH-SPEC-X",
                "origin": "Salem, TN",
                "destination": "Chennai, TN",
                "customer_email": "charlie@example.com",
                "customer_phone": "+91-8877665544",
                "status": ShipmentStatusEnum.DELIVERED
            },
            {
                "tracking_number": "DTDC-HYD-1122",
                "provider_code": "DTDC",
                "product_id": "OFFICE-STATIONERY",
                "origin": "Erode, TN",
                "destination": "Tiruppur, TN",
                "customer_email": "david@example.com",
                "customer_phone": "+91-7766554433",
                "status": ShipmentStatusEnum.DELAYED
            }
        ]

        for s_data in sample_shipments:
            # Check if exists
            existing = db.query(Shipment).filter(Shipment.tracking_number == s_data["tracking_number"]).first()
            if existing:
                print(f"Shipment {s_data['tracking_number']} already exists. Skipping.")
                continue

            provider = provider_map.get(s_data["provider_code"])
            if not provider:
                print(f"Provider {s_data['provider_code']} not found. Skipping.")
                continue

            shipment = Shipment(
                tracking_number=s_data["tracking_number"],
                provider_id=provider.id,
                user_id=user.id,
                status=s_data["status"],
                product_id=s_data["product_id"],
                origin=s_data["origin"],
                destination=s_data["destination"],
                customer_email=s_data["customer_email"],
                customer_phone=s_data["customer_phone"],
                ordered_at=datetime.now() - timedelta(days=2),
                estimated_delivery=datetime.now() + timedelta(days=2) if s_data["status"] != ShipmentStatusEnum.DELIVERED else datetime.now()
            )
            db.add(shipment)
            db.commit()
            db.refresh(shipment)

            # Add an event for the current status
            event = ShipmentEvent(
                shipment_id=shipment.id,
                status=s_data["status"],
                location=s_data["origin"] if s_data["status"] == ShipmentStatusEnum.PICKED_UP else s_data["destination"],
                description=f"Initial seed status: {s_data['status']}",
                timestamp=datetime.now()
            )
            db.add(event)
            db.commit()
            print(f"Added shipment: {s_data['tracking_number']} (Product: {s_data['product_id']})")

    except Exception as e:
        print(f"Error seeding data: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    seed_data()
