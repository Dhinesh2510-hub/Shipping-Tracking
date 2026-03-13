"""
Seed script to initialize Supabase PostgreSQL with real-world shipping data.
Run from project root: .\.venv\Scripts\python.exe seed_supabase.py
"""

import sys
import os
import random
import uuid
from datetime import datetime, timedelta
from dotenv import load_dotenv

# Load environment variables
load_dotenv(os.path.join(os.path.dirname(__file__), 'backend', '.env'))

# Add backend to sys.path
sys.path.append(os.path.join(os.getcwd(), 'backend'))

# Use the TARGET_DATABASE_URL from .env if available, else DATABASE_URL
db_url = os.getenv("TARGET_DATABASE_URL") or os.getenv("DATABASE_URL")
if not db_url:
    print("❌ Error: No DATABASE_URL found in backend/.env")
    sys.exit(1)

print(f"📡 Using Database: {db_url.split('@')[-1]}") # Print host only for security

# Override DATABASE_URL for app imports
os.environ["DATABASE_URL"] = db_url

from app.database import SessionLocal, engine, Base
from app.models.models import (
    User, CourierProvider, Shipment, ShipmentEvent, 
    ShipmentStatusEnum, ShipmentTelemetry, AnomalyLog, BlockchainRecord
)
from app.core.security import get_password_hash

# Ensure all tables exist in Supabase
print("🛠️  Ensuring tables exist...")
Base.metadata.create_all(bind=engine)

db = SessionLocal()

def seed_admin():
    email = "admin@trackport.com"
    admin = db.query(User).filter(User.email == email).first()
    if not admin:
        admin = User(
            email=email,
            hashed_password=get_password_hash("Admin@123"),
            full_name="System Administrator",
            role="admin",
            is_active=True,
        )
        db.add(admin)
        db.commit()
        print(f"✅ Admin created: {email} / Admin@123")
    else:
        print("ℹ️  Admin already exists.")
    return admin

def seed_providers():
    providers_data = [
        {"name": "FedEx India", "code": "FEDEX"},
        {"name": "Delhivery", "code": "DELHIVERY"},
        {"name": "BlueDart", "code": "BLUEDART"},
        {"name": "DTDC", "code": "DTDC"},
        {"name": "India Post", "code": "INDIAPOST"},
        {"name": "DHL Express", "code": "DHL"}
    ]
    providers = {}
    for p in providers_data:
        existing = db.query(CourierProvider).filter(CourierProvider.code == p["code"]).first()
        if not existing:
            new_p = CourierProvider(name=p["name"], code=p["code"], is_active=True)
            db.add(new_p)
            db.commit()
            db.refresh(new_p)
            providers[p["code"]] = new_p
            print(f"✅ Provider added: {p['name']}")
        else:
            providers[p["code"]] = existing
            print(f"ℹ️  Provider {p['name']} already exists.")
    return providers

def seed_shipments(admin_user, providers):
    print("📦 Seeding shipments...")
    
    india_cities = [
        {"name": "Chennai, TN", "lat": 13.0827, "lng": 80.2707},
        {"name": "Bangalore, KA", "lat": 12.9716, "lng": 77.5946},
        {"name": "Mumbai, MH", "lat": 19.0760, "lng": 72.8777},
        {"name": "Delhi, DL", "lat": 28.6139, "lng": 77.2090},
        {"name": "Hyderabad, TS", "lat": 17.3850, "lng": 78.4867},
        {"name": "Pune, MH", "lat": 18.5204, "lng": 73.8567},
        {"name": "Kolkata, WB", "lat": 22.5726, "lng": 88.3639},
        {"name": "Ahmedabad, GJ", "lat": 23.0225, "lng": 72.5714},
        {"name": "Coimbatore, TN", "lat": 11.0168, "lng": 76.9558},
        {"name": "Salem, TN", "lat": 11.6643, "lng": 78.1460},
    ]

    shipment_samples = [
        {"tn": "DLV-MAA-1001", "pc": "DELHIVERY", "pid": "IPHONE-15-PRO", "status": "in_transit"},
        {"tn": "BLU-BOM-2002", "pc": "BLUEDART", "pid": "MACBOOK-M3", "status": "picked_up"},
        {"tn": "IND-DEL-3003", "pc": "INDIAPOST", "pid": "LEGAL-DOCS-01", "status": "pending"},
        {"tn": "DTD-CBE-4004", "pc": "DTDC", "pid": "COTTON-GARMENTS", "status": "delivered"},
        {"tn": "DLV-HYD-5005", "pc": "DELHIVERY", "pid": "PHARMA-DRUG-X", "status": "delayed"},
        {"tn": "FED-BGL-6006", "pc": "FEDEX", "pid": "SERVER-CHASSIS-1", "status": "in_transit"},
        {"tn": "DHL-MAA-7007", "pc": "DHL", "pid": "CHIP-SAMPLES-TSMC", "status": "out_for_delivery"},
        {"tn": "BLU-PNQ-8008", "pc": "BLUEDART", "pid": "AUTO-ENGINE-PART", "status": "cancelled"},
        {"tn": "TRK-IND-9009", "pc": "INDIAPOST", "pid": "HANDICRAFTS-SET", "status": "picked_up"},
        {"tn": "ANOMALY-TRAFFIC", "pc": "DELHIVERY", "pid": "CRITICAL-HARDWARE", "status": "in_transit"},
    ]

    created_shipments = []
    
    # 1. Process Core Samples
    for s in shipment_samples:
        existing = db.query(Shipment).filter(Shipment.tracking_number == s["tn"]).first()
        if existing:
            print(f"ℹ️  Shipment {s['tn']} already exists.")
            created_shipments.append(existing)
            continue

        origin = random.choice(india_cities)
        dest = random.choice([c for c in india_cities if c["name"] != origin["name"]])
        
        cur_lat, cur_lng = origin["lat"], origin["lng"]
        if s["status"] in ["in_transit", "out_for_delivery", "delayed"]:
            ratio = random.uniform(0.2, 0.8)
            cur_lat = origin["lat"] + (dest["lat"] - origin["lat"]) * ratio
            cur_lng = origin["lng"] + (dest["lng"] - origin["lng"]) * ratio
        elif s["status"] == "delivered":
            cur_lat, cur_lng = dest["lat"], dest["lng"]

        ship = Shipment(
            tracking_number=s["tn"],
            provider_id=providers[s["pc"]].id,
            user_id=admin_user.id,
            status=s["status"],
            product_id=s["pid"],
            origin=origin["name"],
            destination=dest["name"],
            origin_lat=origin["lat"],
            origin_lng=origin["lng"],
            destination_lat=dest["lat"],
            destination_lng=dest["lng"],
            current_lat=cur_lat,
            current_lng=cur_lng,
            ordered_at=datetime.now() - timedelta(days=random.randint(3, 10)),
            estimated_delivery=datetime.now() + timedelta(days=random.randint(1, 5)),
            delay_risk_score=random.uniform(0, 0.3) if s["status"] != "delayed" else random.uniform(0.7, 1.0)
        )
        db.add(ship)
        db.commit()
        db.refresh(ship)
        created_shipments.append(ship)
        print(f"✅ Shipment added: {s['tn']}")

    # 2. Add 25 additional random shipments to reach 50+ total
    for i in range(25):
        timestamp = datetime.now().strftime("%H%M%S")
        tn = f"RND-{timestamp}-{random.randint(1000, 9999)}"
        existing = db.query(Shipment).filter(Shipment.tracking_number == tn).first()
        if existing: continue

        origin = random.choice(india_cities)
        dest = random.choice([c for c in india_cities if c["name"] != origin["name"]])
        status = random.choice(["in_transit", "picked_up", "delivered", "delayed", "out_for_delivery"])
        
        cur_lat, cur_lng = origin["lat"], origin["lng"]
        if status in ["in_transit", "out_for_delivery", "delayed"]:
            ratio = random.uniform(0.1, 0.9)
            cur_lat = origin["lat"] + (dest["lat"] - origin["lat"]) * ratio
            cur_lng = origin["lng"] + (dest["lng"] - origin["lng"]) * ratio
        elif status == "delivered":
            cur_lat, cur_lng = dest["lat"], dest["lng"]

        ship = Shipment(
            tracking_number=tn,
            provider_id=random.choice(list(providers.values())).id,
            user_id=admin_user.id,
            status=status,
            product_id=f"ITEM-{random.randint(100, 999)}",
            origin=origin["name"],
            destination=dest["name"],
            origin_lat=origin["lat"],
            origin_lng=origin["lng"],
            destination_lat=dest["lat"],
            destination_lng=dest["lng"],
            current_lat=cur_lat,
            current_lng=cur_lng,
            ordered_at=datetime.now() - timedelta(days=random.randint(1, 15)),
            estimated_delivery=datetime.now() + timedelta(days=random.randint(2, 7)),
            delay_risk_score=random.uniform(0, 0.5) if status != "delayed" else random.uniform(0.6, 1.0)
        )
        db.add(ship)
        db.commit()
        db.refresh(ship)
        created_shipments.append(ship)
        print(f"✅ Random Shipment added: {tn}")

    return created_shipments

def seed_extras(shipments):
    print("📈 Seeding telemetry and anomalies...")
    for ship in shipments:
        # Telemetry
        if ship.status in ["in_transit", "out_for_delivery", "delayed"]:
            for i in range(5):
                telemetry = ShipmentTelemetry(
                    shipment_id=ship.id,
                    temperature_c=random.uniform(20.0, 25.0),
                    humidity_percent=random.uniform(40.0, 60.0),
                    battery_percent=random.uniform(80.0, 100.0),
                    status_code="NORMAL",
                    timestamp=datetime.now() - timedelta(minutes=i*30)
                )
                db.add(telemetry)
        
        # Anomaly
        if "ANOMALY" in ship.tracking_number:
            anomaly = AnomalyLog(
                shipment_id=ship.id,
                type="route_deviation",
                description="Shipment is moving away from planned destination corridor.",
                severity="high",
                location_context={"lat": ship.current_lat, "lng": ship.current_lng}
            )
            db.add(anomaly)
            print(f"⚠️  Anomaly logged for {ship.tracking_number}")

        # Blockchain (Simulated Record)
        record = BlockchainRecord(
            shipment_id=ship.id,
            previous_hash=None,
            current_hash=uuid.uuid4().hex,
            payload={"status": ship.status, "last_lat": ship.current_lat, "last_lng": ship.current_lng}
        )
        db.add(record)
    
    db.commit()

def check_counts():
    print("\n📊 Database Status:")
    print(f"   Users: {db.query(User).count()}")
    print(f"   Providers: {db.query(CourierProvider).count()}")
    print(f"   Shipments: {db.query(Shipment).count()}")
    print(f"   Events: {db.query(ShipmentEvent).count()}")
    print(f"   Telemetry: {db.query(ShipmentTelemetry).count()}")
    print(f"   Anomalies: {db.query(AnomalyLog).count()}")

if __name__ == "__main__":
    try:
        admin = seed_admin()
        providers = seed_providers()
        shipments = seed_shipments(admin, providers)
        seed_extras(shipments)
        check_counts()
        print("\n🎉 Seeding complete for Supabase!")
    except Exception as e:
        print(f"❌ Critical error during seeding: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()
