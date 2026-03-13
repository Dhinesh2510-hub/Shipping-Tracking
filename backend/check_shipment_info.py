import os
import sys
from sqlalchemy import create_engine, text

# Add backend to path
sys.path.append(os.getcwd())
from app.config import settings

def get_shipment_info(tn="IND-DEL-3003"):
    engine = create_engine(settings.DATABASE_URL)
    with engine.connect() as conn:
        q = text("""
            SELECT s.origin, s.destination, p.name 
            FROM shipments s 
            JOIN courier_providers p ON s.provider_id = p.id 
            WHERE s.tracking_number = :tn
        """)
        res = conn.execute(q, {"tn": tn}).first()
        print(f"RESULT: {res}")

if __name__ == "__main__":
    get_shipment_info()
