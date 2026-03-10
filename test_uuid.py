import sys, os
sys.path.append(os.path.join(os.getcwd(), 'backend'))
from app.database import SessionLocal
from app.models.models import User
from uuid import uuid4
db = SessionLocal()
try:
    # This should fail if the UUID column is purely PostgreSQL
    user = db.query(User).filter(User.id == str(uuid4())).first()
    print('Query succeeded')
except Exception as e:
    print(f'Query failed: {type(e).__name__}: {e}')
db.close()
