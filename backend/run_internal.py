import os
import sys
import uvicorn
import logging

# Set up logging to see everything
logging.basicConfig(level=logging.DEBUG)

# Load environment variables from .env first
from dotenv import load_dotenv
load_dotenv()

# Use DATABASE_URL from environment/env if available, fallback to local sqlite
db_url = os.getenv("DATABASE_URL")
if not db_url:
    db_url = "sqlite:///shipping.db"
    os.environ["DATABASE_URL"] = db_url

print(f"📡 Initializing with DATABASE_URL: {db_url.split('@')[-1] if '@' in db_url else db_url}")

# Add current dir to path
sys.path.append(os.getcwd())

if __name__ == "__main__":
    try:
        from app.main import app
        print("Backend starting on http://127.0.0.1:8000")
        uvicorn.run(app, host="127.0.0.1", port=8000, log_level="debug")
    except Exception as e:
        print(f"FAILED TO START: {e}")
        import traceback
        traceback.print_exc()
