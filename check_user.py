import sys, os
sys.path.append(os.path.join(os.getcwd(), 'backend'))
from app.database import SessionLocal
from app.models.models import User
from app.core import security
db = SessionLocal()
user = db.query(User).filter(User.email == 'admin@trackport.com').first()
if user:
    print(f'User found: {user.email}')
    print(f'Role: {user.role}')
    print(f'Is active: {user.is_active}')
    is_valid = security.verify_password('Admin@123', user.hashed_password)
    print(f'Password Admin@123 is valid: {is_valid}')
else:
    print('User NOT found!')
db.close()
