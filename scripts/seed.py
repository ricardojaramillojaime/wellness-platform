"""Create the first admin user. Run from the backend folder:

    python ../scripts/seed.py

Reads ADMIN_EMAIL and ADMIN_PASSWORD from backend/.env (never hard-coded).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))
sys.path.insert(0, os.getcwd())  # inside Docker the app lives in the working dir

from app.database import SessionLocal  # noqa: E402
from app.models import User  # noqa: E402
from app.services.security import hash_password  # noqa: E402


def main() -> None:
    email = os.getenv("ADMIN_EMAIL", "admin@example.com")
    password = os.getenv("ADMIN_PASSWORD")
    if not password or len(password) < 8:
        sys.exit("Set ADMIN_PASSWORD (at least 8 characters) in backend/.env")

    db = SessionLocal()
    try:
        if db.query(User).filter(User.email == email).first():
            print(f"Admin {email} already exists, nothing to do.")
            return
        db.add(
            User(
                email=email,
                password_hash=hash_password(password),
                full_name="Administrador",
                role="admin",
            )
        )
        db.commit()
        print(f"Admin {email} created.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
