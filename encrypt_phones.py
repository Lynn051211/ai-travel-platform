"""Script to encrypt existing phone numbers in the database."""
import sys
sys.path.insert(0, "/app")
from database import SessionLocal
from models.user import User
from utils import encrypt_phone, decrypt_phone

db = SessionLocal()
try:
    users = db.query(User).all()
    count = 0
    for u in users:
        if u.phone and not u.phone.startswith("g"):  # not already encrypted
            plain = u.phone
            u.phone = encrypt_phone(plain)
            count += 1
            print(f"Encrypted: {u.username} -> {u.phone[:20]}... (original masked: {plain[:3]}****{plain[-4:]})")
    if count > 0:
        db.commit()
        print(f"\nDone. Encrypted {count} phone numbers.")
    else:
        print("All phones already encrypted.")
finally:
    db.close()
