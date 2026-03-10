import os
import sys

# Ensure we can import app
backend_dir = os.path.dirname(os.path.abspath(__file__))
if backend_dir not in sys.path:
    sys.path.append(backend_dir)

from app.database import SessionLocal, Base, engine
from app.models.models import User
from app.core import security

def ensure_admin_user(email: str = "admin@trackport.com", password: str = "Admin@123"):
    """Create or update an admin user with the given email/password.

    This uses the application's password hash function so authentication works.
    """
    # Ensure tables exist
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        user = db.query(User).filter(User.email == email).first()
        if user:
            print(f"Updating password for existing admin: {email}")
            user.hashed_password = security.get_password_hash(password)
            user.is_active = True
            user.role = "admin"
            db.commit()
            print("Password updated successfully.")
        else:
            print(f"Creating new admin user: {email}")
            new_user = User(
                email=email,
                hashed_password=security.get_password_hash(password),
                full_name="System Admin",
                is_active=True,
                role="admin",
            )
            db.add(new_user)
            db.commit()
            print("Admin user created successfully.")
    except Exception as e:
        print(f"Error: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    ensure_admin_user()
