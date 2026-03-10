"""
One-time script to seed an admin user in the local SQLite database.
Run from project root: python seed_admin.py

Default credentials:
  Email:    admin@trackport.com
  Password: Admin@123
"""

import sys, os
sys.path.append(os.path.join(os.getcwd(), 'backend'))

from app.database import SessionLocal, engine
from app.models.models import User
from app.core.security import get_password_hash
from app.database import Base

# Ensure tables exist
Base.metadata.create_all(bind=engine)

db = SessionLocal()

ADMIN_EMAIL    = "admin@trackport.com"
ADMIN_PASSWORD = "Admin@123"
ADMIN_NAME     = "Admin User"

existing = db.query(User).filter(User.email == ADMIN_EMAIL).first()
if existing:
    print(f"✅ Admin user already exists: {ADMIN_EMAIL}")
else:
    admin = User(
        email=ADMIN_EMAIL,
        hashed_password=get_password_hash(ADMIN_PASSWORD),
        full_name=ADMIN_NAME,
        role="admin",
        is_active=True,
    )
    db.add(admin)
    db.commit()
    db.refresh(admin)
    print(f"🎉 Admin user created!")
    print(f"   Email:    {ADMIN_EMAIL}")
    print(f"   Password: {ADMIN_PASSWORD}")
    print(f"   Role:     admin")

db.close()
