import os
import sys
import uvicorn

# Add backend to sys.path
sys.path.append(os.path.join(os.getcwd(), 'backend'))

# Load environment variables from backend/.env first
from dotenv import load_dotenv
env_path = os.path.join(os.getcwd(), 'backend', '.env')
load_dotenv(env_path)

# Ensure we use the DATABASE_URL from .env (Supabase) if it exists
# This makes Supabase the permanent default for the project
db_url = os.getenv("DATABASE_URL")
if not db_url:
    print("⚠️ No DATABASE_URL found in .env, falling back to local SQLite.")
    db_path = os.path.abspath(os.path.join(os.getcwd(), 'backend', 'shipping.db'))
    db_url = f"sqlite:///{db_path}"
    os.environ["DATABASE_URL"] = db_url

print(f"🚀 Initializing with DATABASE_URL: {db_url.split('@')[-1] if '@' in db_url else db_url}")

if __name__ == "__main__":
    try:
        from app.main import app
        uvicorn.run(app, host="127.0.0.1", port=8001, log_level="debug")
    except Exception as e:
        print(f"CRITICAL ERROR: {e}")
        import traceback
        traceback.print_exc()
