"""Migrate local SQLite data into the Supabase Postgres database.
"""

import os
import sys
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

# Add backend to sys.path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

# Load environment explicitly
env_path = os.path.join(os.path.dirname(__file__), '..', '.env')
load_dotenv(env_path)

from app.models import models

def migrate_table(src_session, dst_session, model):
    """Copy all rows for `model` from src to dst."""
    print(f"Migrating {model.__tablename__}...")
    rows = src_session.query(model).all()
    for row in rows:
        dst_session.merge(row)
    dst_session.commit()
    print(f"  -> {len(rows)} rows migrated")

def main():
    source_url = os.getenv("SOURCE_DATABASE_URL")
    target_url = os.getenv("TARGET_DATABASE_URL")

    if not source_url:
        print("❌ SOURCE_DATABASE_URL not found")
        sys.exit(1)
    if not target_url:
        print("❌ TARGET_DATABASE_URL not found")
        sys.exit(1)

    print(f"📡 Source: {source_url}")
    print(f"📡 Target Host: {target_url.split('@')[-1]}")

    src_engine = create_engine(source_url)
    dst_engine = create_engine(target_url)

    SrcSession = sessionmaker(bind=src_engine)
    DstSession = sessionmaker(bind=dst_engine)

    src = SrcSession()
    dst = DstSession()

    print("🛠️ Ensuring tables exist on target...")
    models.Base.metadata.create_all(bind=dst_engine)

    try:
        migrate_table(src, dst, models.User)
        migrate_table(src, dst, models.CourierProvider)
        migrate_table(src, dst, models.Shipment)
        migrate_table(src, dst, models.ShipmentEvent)
        migrate_table(src, dst, models.Notification)
        migrate_table(src, dst, models.AuditLog)
        migrate_table(src, dst, models.AnomalyLog)
        migrate_table(src, dst, models.ShipmentTelemetry)
        migrate_table(src, dst, models.BlockchainRecord)
        print("\n✅ Migration complete.")
    except Exception as e:
        print(f"❌ Migration failed: {e}")
        dst.rollback()
        raise
    finally:
        src.close()
        dst.close()

if __name__ == "__main__":
    main()
