import os
import sys
from datetime import datetime, timedelta
import random

# Ensure we can import app
backend_dir = os.path.dirname(os.path.abspath(__file__))
if backend_dir not in sys.path:
    sys.path.append(backend_dir)

from app.database import engine, Base, SessionLocal
from app.models.models import User, CourierProvider, Shipment, ShipmentEvent, ShipmentStatusEnum
from app.config import settings

def seed_tn_pro():
    db = SessionLocal()
    try:
        # 1. Get the admin user
        user = db.query(User).filter(User.email == "admin@trackport.ai").first()
        if not user:
            print("Admin user not found. Please run seed.py first.")
            return

        # 2. Get providers
        providers = db.query(CourierProvider).all()
        if not providers:
            print("Providers not found. Please run seed.py first.")
            return
        
        provider_map = {p.code: p for p in providers}
        statuses = [
            ShipmentStatusEnum.PICKED_UP,
            ShipmentStatusEnum.IN_TRANSIT,
            ShipmentStatusEnum.OUT_FOR_DELIVERY,
            ShipmentStatusEnum.DELIVERED,
            ShipmentStatusEnum.DELAYED
        ]

        tn_cities = [
            "Chennai, Tamil Nadu", "Coimbatore, Tamil Nadu", "Madurai, Tamil Nadu", 
            "Tiruchirappalli, Tamil Nadu", "Salem, Tamil Nadu", "Erode, Tamil Nadu",
            "Tiruppur, Tamil Nadu", "Vellore, Tamil Nadu", "Thoothukudi, Tamil Nadu",
            "Nagercoil, Tamil Nadu", "Thanjavur, Tamil Nadu", "Dindigul, Tamil Nadu",
            "Tirunelveli, Tamil Nadu", "Kanchipuram, Tamil Nadu", "Tiruvannamalai, Tamil Nadu",
            "Kumbakonam, Tamil Nadu", "Rajapalayam, Tamil Nadu", "Sivakasi, Tamil Nadu",
            "Pollachi, Tamil Nadu", "Udhagamandalam, Tamil Nadu", "Hosur, Tamil Nadu",
            "Karaikudi, Tamil Nadu", "Neyveli, Tamil Nadu", "Pudukkottai, Tamil Nadu",
            "Nagapattinam, Tamil Nadu", "Namakkal, Tamil Nadu", "Karur, Tamil Nadu",
            "Theni, Tamil Nadu", "Virudhunagar, Tamil Nadu", "Krishnagiri, Tamil Nadu"
        ]

        products = ["CHIP-X1", "SOLAR-NODE-A1", "HYDRO-COOL", "SENSE-TN-99", "POWER-VAULT"]

        print(f"Seeding 30 Tamil Nadu specific shipments for {user.email}...")

        for i in range(30):
            provider_code = random.choice(list(provider_map.keys()))
            provider = provider_map[provider_code]
            status = random.choice(statuses)
            tracking_num = f"TN-{provider_code}-{random.randint(10000, 99999)}"
            
            origin = random.choice(tn_cities)
            destination = random.choice([c for c in tn_cities if c != origin])
            
            shipment = Shipment(
                tracking_number=tracking_num,
                provider_id=provider.id,
                user_id=user.id,
                status=status,
                product_id=random.choice(products),
                origin=origin,
                destination=destination,
                customer_email=f"tn_user_{i}@example.in",
                customer_phone=f"+91-{random.randint(70000, 99999)}-{random.randint(10000, 99999)}",
                ordered_at=datetime.now() - timedelta(days=random.randint(2, 7)),
                estimated_delivery=datetime.now() + timedelta(days=random.randint(1, 4))
            )
            db.add(shipment)
            db.commit()
            db.refresh(shipment)

            # Add initial event
            db.add(ShipmentEvent(
                shipment_id=shipment.id,
                status="ordered",
                location=shipment.origin,
                description="Package registered at origin hub",
                timestamp=shipment.ordered_at
            ))
            
            # Add current status event
            db.add(ShipmentEvent(
                shipment_id=shipment.id,
                status=status,
                location=shipment.origin if status != ShipmentStatusEnum.DELIVERED else shipment.destination,
                description=f"Status update: {status} in Tamil Nadu Logistics Network",
                timestamp=datetime.now() - timedelta(hours=random.randint(1, 12))
            ))
            db.commit()
            print(f"Added: {tracking_num} | {origin} -> {destination}")

        print("Tamil Nadu data seeding completed!")

    except Exception as e:
        print(f"Error: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    seed_tn_pro()
