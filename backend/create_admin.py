#!/usr/bin/env python3
import sys
sys.path.insert(0, '/app')

from app.db.session import SessionLocal
from app.crud.user import create_user
from app.schemas.user import UserCreate

def create_admin():
    db = SessionLocal()
    try:
        # Check if admin already exists
        from app.models.user import User
        admin = db.query(User).filter(User.username == "admin").first()
        
        if admin:
            print("Admin user already exists")
            return
        
        # Create admin user
        user_data = UserCreate(
            username="admin",
            email="admin@airesume.com",
            password="admin123"
        )
        
        admin_user = create_user(db=db, user=user_data)
        admin_user.is_admin = True
        db.commit()
        
        print("Admin user created successfully!")
        print("Username: admin")
        print("Password: admin123")
        print("Please change the password after first login!")
        
    except Exception as e:
        print(f"Error creating admin: {str(e)}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    create_admin()
