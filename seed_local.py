import sys, os
sys.path.append(os.path.join(os.getcwd(), 'backend'))

from app.database import SessionLocal
from app.models.models import User, CourierProvider, Shipment, ShipmentEvent, ShipmentStatusEnum
from datetime import datetime, timedelta

db = SessionLocal()
user = db.query(User).first()
providers = {p.code: p for p in db.query(CourierProvider).all()}

samples = [
    {"tn": "TRK-NYC-7782", "pc": "FEDEX", "pid": "PREMIUM-GLASS-01", "o": "New York, NY", "d": "Memphis, TN", "ce": "alice@example.com", "cp": "+1-555-0101", "s": ShipmentStatusEnum.IN_TRANSIT},
    {"tn": "DLV-BOM-9901", "pc": "DELHIVERY", "pid": "ECO-PACK-V2", "o": "Mumbai, IN", "d": "Delhi, IN", "ce": "bob@example.com", "cp": "+91-9876543210", "s": ShipmentStatusEnum.PICKED_UP},
    {"tn": "BD-BLR-4432", "pc": "BLUEDART", "pid": "TECH-SPEC-X", "o": "Bangalore, IN", "d": "Chennai, IN", "ce": "charlie@example.com", "cp": "+91-8877665544", "s": ShipmentStatusEnum.DELIVERED},
    {"tn": "DTDC-HYD-1122", "pc": "DTDC", "pid": "OFFICE-STATIONERY", "o": "Hyderabad, IN", "d": "Mumbai, IN", "ce": "david@example.com", "cp": "+91-7766554433", "s": ShipmentStatusEnum.DELAYED},
    {"tn": "FDX-LAX-5567", "pc": "FEDEX", "pid": "ELECTRONICS-PRO", "o": "Los Angeles, CA", "d": "Seattle, WA", "ce": "eve@example.com", "cp": "+1-555-0202", "s": ShipmentStatusEnum.OUT_FOR_DELIVERY},
    {"tn": "DLV-KOL-3344", "pc": "DELHIVERY", "pid": "FASHION-ELITE", "o": "Kolkata, IN", "d": "Pune, IN", "ce": "frank@example.com", "cp": "+91-6655443322", "s": ShipmentStatusEnum.PENDING},
]

for s in samples:
    if db.query(Shipment).filter(Shipment.tracking_number == s["tn"]).first():
        print(f"  Skipping {s['tn']} (exists)")
        continue
    ship = Shipment(
        tracking_number=s["tn"], provider_id=providers[s["pc"]].id, user_id=user.id,
        status=s["s"], product_id=s["pid"], origin=s["o"], destination=s["d"],
        customer_email=s["ce"], customer_phone=s["cp"],
        ordered_at=datetime.now() - timedelta(days=3),
        estimated_delivery=datetime.now() + timedelta(days=2) if s["s"] != ShipmentStatusEnum.DELIVERED else datetime.now() - timedelta(hours=6)
    )
    db.add(ship)
    db.commit()
    db.refresh(ship)
    
    # Add multiple events for richer detail
    events_map = {
        ShipmentStatusEnum.PENDING: [("pending", "Order placed", 0)],
        ShipmentStatusEnum.PICKED_UP: [("pending", "Order placed", 0), ("picked_up", "Package picked up by courier", 6)],
        ShipmentStatusEnum.IN_TRANSIT: [("pending", "Order placed", 0), ("picked_up", "Package picked up", 6), ("in_transit", "In transit to destination hub", 18)],
        ShipmentStatusEnum.OUT_FOR_DELIVERY: [("pending", "Order placed", 0), ("picked_up", "Picked up", 6), ("in_transit", "In transit", 18), ("out_for_delivery", "Out for delivery", 48)],
        ShipmentStatusEnum.DELIVERED: [("pending", "Order placed", 0), ("picked_up", "Picked up", 6), ("in_transit", "In transit", 18), ("out_for_delivery", "Out for delivery", 48), ("delivered", "Delivered successfully", 54)],
        ShipmentStatusEnum.DELAYED: [("pending", "Order placed", 0), ("picked_up", "Picked up", 6), ("in_transit", "In transit", 18), ("delayed", "Shipment delayed due to weather", 36)],
    }
    for evt_status, evt_desc, hrs in events_map.get(s["s"], []):
        evt = ShipmentEvent(
            shipment_id=ship.id, status=evt_status, location=s["o"],
            description=evt_desc, timestamp=datetime.now() - timedelta(hours=54-hrs)
        )
        db.add(evt)
    db.commit()
    print(f"  Added {s['tn']} ({s['s']})")

print(f"\nTotal shipments: {db.query(Shipment).count()}")
print(f"Total events: {db.query(ShipmentEvent).count()}")
db.close()
