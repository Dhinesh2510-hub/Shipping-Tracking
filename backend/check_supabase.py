import os
import sys
from sqlalchemy import create_engine, text

# Add backend to path for config
sys.path.append(os.getcwd())

def check_data():
    # Use the URL directly from the environment or settings
    url = "postgresql://postgres:Dhinesh%402510@db.rjbvhduluxdxmfmucxpj.supabase.co:5432/postgres"
    print(f"Connecting to: {url.split('@')[1]}")
    
    try:
        engine = create_engine(url, connect_args={"connect_timeout": 5})
        with engine.connect() as conn:
            s_count = conn.execute(text("SELECT count(*) FROM shipments")).scalar()
            e_count = conn.execute(text("SELECT count(*) FROM shipment_events")).scalar()
            print(f"--- SUPABASE DATA REPORT ---")
            print(f"Shipments: {s_count}")
            print(f"Events:    {e_count}")
            print(f"----------------------------")
    except Exception as e:
        print(f"FAILED TO CONNECT TO SUPABASE: {e}")

if __name__ == "__main__":
    check_data()
