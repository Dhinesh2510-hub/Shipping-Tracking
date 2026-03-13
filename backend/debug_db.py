import json
from sqlalchemy import create_engine, text
import os
import uuid
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()
url = os.getenv("DATABASE_URL")
engine = create_engine(url)

tn = "IND-DEL-3003"

def default_serializer(obj):
    if isinstance(obj, (datetime, uuid.UUID)):
        return str(obj)
    raise TypeError(f"Type {type(obj)} not serializable")

with engine.connect() as conn:
    s = conn.execute(text("SELECT * FROM shipments WHERE tracking_number = :tn"), {"tn": tn}).first()
    if s:
        print(json.dumps(s._asdict(), default=default_serializer, indent=2))
        events = conn.execute(text("SELECT status, location, timestamp FROM shipment_events WHERE shipment_id = :sid ORDER BY timestamp DESC LIMIT 3"), {"sid": s.id}).fetchall()
        print("\nEvents:")
        for e in events:
            print(json.dumps(e._asdict(), default=default_serializer))
    else:
        print("Not found.")
