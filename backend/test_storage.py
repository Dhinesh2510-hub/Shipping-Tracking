import os
from dotenv import load_dotenv
from supabase import create_client

load_dotenv()
url = os.getenv("SUPABASE_URL")
key = os.getenv("SUPABASE_SERVICE_ROLE_KEY")

print(f"URL: {url}")
print(f"Key exists: {bool(key)}")

if not url or not key:
    print("Missing credentials")
    exit(1)

import traceback

try:
    client = create_client(url, key)
    print("Client created")
    print("Attempting to list buckets...")
    buckets = client.storage.list_buckets()
    print(f"Buckets: {[b.name for b in buckets]}")
except Exception as e:
    print(f"Error type: {type(e)}")
    print(f"Error message: {e}")
    traceback.print_exc()
