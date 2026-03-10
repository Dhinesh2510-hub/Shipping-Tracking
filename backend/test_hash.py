import os
import sys
import sqlite3

# Ensure we can import app
backend_dir = os.path.dirname(os.path.abspath(__file__))
if backend_dir not in sys.path:
    sys.path.append(backend_dir)

from app.core import security

def test_hash():
    password = "admin123"
    
    conn = sqlite3.connect('shipping.db')
    cursor = conn.cursor()
    cursor.execute('SELECT hashed_password FROM users WHERE email=?', ('admin@trackport.ai',))
    row = cursor.fetchone()
    conn.close()
    
    if not row:
        print("Admin user not found in DB")
        return
        
    db_hash = row[0]
    print(f"Hash from DB: {db_hash}")
    
    try:
        result = security.verify_password(password, db_hash)
        print(f"Verification result: {result}")
    except Exception as e:
        print(f"Verification FAILED with error: {e}")
        
    # Let's generate a fresh one and try it
    new_hash = security.get_password_hash(password)
    print(f"New hash: {new_hash}")
    result_new = security.verify_password(password, new_hash)
    print(f"New hash verification: {result_new}")

if __name__ == "__main__":
    test_hash()
