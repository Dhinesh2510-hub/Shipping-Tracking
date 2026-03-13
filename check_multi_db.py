import os
import sys
import sqlalchemy
from sqlalchemy import text

def check_db(url, name):
    print(f"Checking {name} ({url.split('@')[-1] if '@' in url else url})...")
    try:
        engine = sqlalchemy.create_engine(url)
        with engine.connect() as conn:
            shipments = conn.execute(text("SELECT COUNT(*) FROM shipments")).scalar()
            print(f"Shipments count for {name}: {shipments}")
            return shipments
    except Exception as e:
        import traceback
        traceback.print_exc()
        print(f"Error: {name} unreachable: {e}")
        return None

if __name__ == "__main__":
    remote_url = "postgresql://postgres:Dhinesh%402510@db.rjbvhduluxdxmfmucxpj.supabase.co:5432/postgres"
    local_url = "postgresql://postgres:postgres@127.0.0.1:54322/postgres"
    
    check_db(remote_url, "REMOTE")
    check_db(local_url, "LOCAL")
