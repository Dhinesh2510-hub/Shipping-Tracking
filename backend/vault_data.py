import os
import time
from datetime import datetime
from app.services.storage_service import storage_service

FILES_TO_VAULT = [
    "shipping.db",
    "seed.py",
    "seed_extra.py",
    "seed_tn_pro.py",
    "simulate_realtime.py",
    ".env"
]

BUCKET_NAME = "shipment-vault"

def vault_data():
    print(f"🚀 Initializing Data Vaulting to '{BUCKET_NAME}'...")
    
    # 1. Ensure bucket exists
    if not storage_service.ensure_bucket(BUCKET_NAME):
        print("❌ Failed to ensure/create bucket. Check Supabase credentials.")
        return

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    vault_folder = f"backups/session_{timestamp}"

    # 2. Upload files
    success_count = 0
    for filename in FILES_TO_VAULT:
        if os.path.exists(filename):
            print(f"📦 Vaulting {filename}...")
            with open(filename, "rb") as f:
                dest_path = f"{vault_folder}/{filename}"
                response = storage_service.upload_file(BUCKET_NAME, dest_path, f)
                if response:
                    print(f"✅ Successfully vaulted to {dest_path}")
                    success_count += 1
                else:
                    print(f"❌ Failed to vault {filename}")
        else:
            print(f"⚠️  File {filename} not found locally, skipping.")

    print(f"\n✨ Vaulting complete. {success_count}/{len(FILES_TO_VAULT)} files secured in '{BUCKET_NAME}'.")

if __name__ == "__main__":
    vault_data()
