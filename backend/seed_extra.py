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

def seed_extra_data():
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

        origins = ["Chennai, TN", "Coimbatore, TN", "Madurai, TN", "Salem, TN", "Trichy, TN", "Erode, TN"]
        destinations = ["Tiruppur, TN", "Vellore, TN", "Thoothukudi, TN", "Nagercoil, TN", "Thanjavur, TN", "Dindigul, TN"]
        products = ["GIZMO-9000", "DATA-PAD-PRO", "NEO-SENS-S1", "CORE-CHIP-Z", "FLUX-BATTERY"]

        print(f"Seeding 15 additional shipments for {user.email}...")

        for i in range(15):
            provider_code = random.choice(list(provider_map.keys()))
            provider = provider_map[provider_code]
            status = random.choice(statuses)
            tracking_num = f"{provider_code}-{random.randint(1000, 9999)}-{random.randint(10, 99)}"
            
            shipment = Shipment(
                tracking_number=tracking_num,
                provider_id=provider.id,
                user_id=user.id,
                status=status,
                product_id=random.choice(products),
                origin=random.choice(origins),
                destination=random.choice(destinations),
                customer_email=f"customer_{i}@example.com",
                customer_phone=f"+1-555-0{random.randint(100, 999)}",
                ordered_at=datetime.now() - timedelta(days=random.randint(3, 10)),
                estimated_delivery=datetime.now() + timedelta(days=random.randint(1, 5))
            )
            db.add(shipment)
            db.commit()
            db.refresh(shipment)

            # Add initial event
            db.add(ShipmentEvent(
                shipment_id=shipment.id,
                status="ordered",
                location=shipment.origin,
                description="Package electronic info received",
                timestamp=shipment.ordered_at
            ))
            
            # Add current status event
            db.add(ShipmentEvent(
                shipment_id=shipment.id,
                status=status,
                location=shipment.origin if status != ShipmentStatusEnum.DELIVERED else shipment.destination,
                description=f"Automated update: {status}",
                timestamp=datetime.now() - timedelta(hours=random.randint(1, 24))
            ))
            db.commit()
            print(f"Added: {tracking_num} ({status})")

        print("Extra data seeding completed!")

    except Exception as e:
        print(f"Error: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    seed_extra_data()
