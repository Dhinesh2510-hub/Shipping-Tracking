import sys
import os
from sqlalchemy import create_engine, text

# Add backend to path to import settings
sys.path.append(os.path.join(os.getcwd(), 'backend'))
from app.config import settings

def migrate():
    print(f"Connecting to {settings.DATABASE_URL}...")
    try:
        engine = create_engine(settings.DATABASE_URL)
        with engine.connect() as conn:
            print("Adding customer_email to shipments table...")
            try:
                conn.execute(text("ALTER TABLE shipments ADD COLUMN customer_email VARCHAR;"))
                print("Added customer_email")
            except Exception as e:
                print(f"Skipping customer_email (might already exist): {e}")
            
            print("Adding customer_phone to shipments table...")
            try:
                conn.execute(text("ALTER TABLE shipments ADD COLUMN customer_phone VARCHAR;"))
                print("Added customer_phone")
            except Exception as e:
                print(f"Skipping customer_phone (might already exist): {e}")
                
            conn.commit()
            print("Migration successful")
    except Exception as e:
        print(f"Migration failed: {e}")

if __name__ == "__main__":
    migrate()
