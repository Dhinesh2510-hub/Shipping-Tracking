from sqlalchemy import create_engine, text
import os
from dotenv import load_dotenv

load_dotenv()
url = os.getenv("DATABASE_URL")
engine = create_engine(url)

tn = "IND-DEL-3003"

with engine.connect() as conn:
    s = conn.execute(text("SELECT origin_lat, origin_lng, destination_lat, destination_lng, current_lat, current_lng FROM shipments WHERE tracking_number = :tn"), {"tn": tn}).first()
    if s:
        print(f"Origin Lat: {s.origin_lat}, Origin Lng: {s.origin_lng}")
        print(f"Dest Lat: {s.destination_lat}, Dest Lng: {s.destination_lng}")
        print(f"Current Lat: {s.current_lat}, Current Lng: {s.current_lng}")
    else:
        print("Not found.")
