import os
import sys
from dotenv import load_dotenv

# Add backend to sys.path
sys.path.append(os.path.join(os.getcwd(), 'backend'))
load_dotenv(os.path.join(os.getcwd(), 'backend', '.env'))

from sqlalchemy import create_engine, text

def check_count(url, name):
    try:
        engine = create_engine(url)
        with engine.connect() as conn:
            count = conn.execute(text("SELECT COUNT(*) FROM shipments")).scalar()
            print(f"{name} Count: {count}")
    except Exception as e:
        print(f"{name} Error: {e}")

if __name__ == "__main__":
    remote_url = os.getenv("DATABASE_URL")
    local_url = "postgresql://postgres:postgres@127.0.0.1:54322/postgres"
    
    check_count(remote_url, "REMOTE")
    check_count(local_url, "LOCAL")
