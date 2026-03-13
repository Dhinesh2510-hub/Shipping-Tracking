import os
import sys
from datetime import datetime, timedelta
import hashlib

# Ensure we can import app
backend_dir = os.path.dirname(os.path.abspath(__file__))
if backend_dir not in sys.path:
    sys.path.append(backend_dir)

# CRITICAL: Import Base and Models BEFORE calling create_all
from app.database import engine, Base, SessionLocal
from app.models.models import User, CourierProvider, Shipment, ShipmentEvent, ShipmentStatusEnum
from app.config import settings

def simple_hash(password: str) -> str:
    return f"pbkdf2_sha256$simple${hashlib.sha256(password.encode()).hexdigest()}"

def seed_data():
    print(f"Using Database URL: {settings.SQLALCHEMY_DATABASE_URL}")
    
    # Ensure all tables are created in the SQLite file
    print("Initializing database tables...")
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    try:
        # 1. Get or create a default user
        user = db.query(User).filter(User.email == "admin@trackport.ai").first()
        if not user:
            print("Seeding initial admin user...")
            user = User(
                email="admin@trackport.ai",
                hashed_password=simple_hash("admin123"),
                full_name="System Admin",
                is_active=True,
                role="admin"
            )
            db.add(user)
            db.commit()
            db.refresh(user)
        else:
            print(f"User found: {user.email}")

        # 2. Get providers
        providers = db.query(CourierProvider).all()
        if not providers:
            print("Seeding initial courier providers...")
            initial_providers = [
                {"name": "FedEx", "code": "FEDEX"},
                {"name": "Delhivery", "code": "DELHIVERY"},
                {"name": "Blue Dart", "code": "BLUEDART"},
                {"name": "DTDC", "code": "DTDC"}
            ]
            for p_data in initial_providers:
                p = CourierProvider(**p_data)
                db.add(p)
            db.commit()
            providers = db.query(CourierProvider).all()
        
        provider_map = {p.code: p for p in providers}

        # 3. Sample Shipments
        sample_shipments = [
            {"tracking_number": "DLV-MAA-1001", "provider_code": "DELHIVERY", "product_id": "SMARTPHONE-Z1", "origin": "Chennai, TN", "destination": "Bangalore, IN", "status": ShipmentStatusEnum.IN_TRANSIT},
            {"tracking_number": "BLU-BOM-2002", "provider_code": "BLUEDART", "product_id": "LAPTOP-X5", "origin": "Mumbai, IN", "destination": "Hyderabad, IN", "status": ShipmentStatusEnum.PICKED_UP},
            {"tracking_number": "IND-DEL-3003", "provider_code": "INDIAPOST", "product_id": "DOCS-LEGAL", "origin": "Delhi, IN", "destination": "Madurai, TN", "status": ShipmentStatusEnum.PENDING},
            {"tracking_number": "DTD-CBE-4004", "provider_code": "DTDC", "product_id": "TEXTILES-KRP", "origin": "Coimbatore, TN", "destination": "Chennai, TN", "status": ShipmentStatusEnum.DELIVERED},
            {"tracking_number": "DLV-HYD-5005", "provider_code": "DELHIVERY", "product_id": "PHARMA-COOL", "origin": "Hyderabad, IN", "destination": "Mumbai, IN", "status": ShipmentStatusEnum.DELAYED},
            {"tracking_number": "ANOMALY_TEST", "provider_code": "FEDEX", "product_id": "SECURITY-VAL-1", "origin": "Bangalore, IN", "destination": "Delhi, IN", "status": ShipmentStatusEnum.IN_TRANSIT},
            {"tracking_number": "DLV-PNQ-7007", "provider_code": "DELHIVERY", "product_id": "AUTO-PARTS", "origin": "Pune, MH", "destination": "Ahmedabad, GJ", "status": ShipmentStatusEnum.IN_TRANSIT},
        ]

        for s_data in sample_shipments:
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
                customer_email=f"customer_{s_data['tracking_number']}@example.com",
                customer_phone="+1-555-9999",
                ordered_at=datetime.now() - timedelta(days=2),
                estimated_delivery=datetime.now() + timedelta(days=2) if s_data["status"] != ShipmentStatusEnum.DELIVERED else datetime.now()
            )
            db.add(shipment)
            db.commit()
            db.refresh(shipment)

            db.add(ShipmentEvent(
                shipment_id=shipment.id,
                status=s_data["status"],
                location=s_data["origin"],
                description=f"Initial seed status: {s_data['status']}",
                timestamp=datetime.now()
            ))
            db.commit()
            print(f"Seeded: {s_data['tracking_number']} | SKU: {s_data['product_id']}")

        print("Database seeding completed successfully!")

    except Exception as e:
        print(f"Error: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    seed_data()
