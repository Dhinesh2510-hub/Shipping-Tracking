import sys
import os
from sqlalchemy import create_engine, text

# Add the parent directory to sys.path to import the app modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import engine

def migrate():
    print("Checking database schema...")
    with engine.connect() as conn:
        # Check if columns exist
        result = conn.execute(text("SELECT column_name FROM information_schema.columns WHERE table_name = 'shipments'"))
        columns = [row[0] for row in result]
        
        updates = []
        if 'product_id' not in columns:
            print("Adding 'product_id' column...")
            updates.append("ALTER TABLE shipments ADD COLUMN product_id VARCHAR")
        
        if 'ordered_at' not in columns:
            print("Adding 'ordered_at' column...")
            updates.append("ALTER TABLE shipments ADD COLUMN ordered_at TIMESTAMP WITH TIME ZONE")
            
        if not updates:
            print("Database schema is up to date.")
        else:
            for sql in updates:
                conn.execute(text(sql))
            conn.commit()
            print("Migration completed successfully.")

if __name__ == "__main__":
    try:
        migrate()
    except Exception as e:
        print(f"Migration failed: {e}")
        sys.exit(1)
