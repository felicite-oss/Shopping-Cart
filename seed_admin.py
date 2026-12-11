import asyncio
import bcrypt
import reflex as rx
from sqlmodel import select
from reflex_inventory.models import User

def hash_password(password: str) -> str:
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')

async def seed_admin():
    print("Connecting to database...")
    async with rx.asession() as session:
        # Check if the admin already exists
        existing_admin = (await session.exec(select(User).where(User.username == "admin@gmail.com"))).first()
        
        if existing_admin:
            print("✅ Admin account already exists in the database!")
        else:
            # Hash the password
            hashed_pw = hash_password("admin123")
            
            # Create the new admin user
            new_admin = User(
                username="admin@gmail.com",
                password=hashed_pw,
                role="admin"
            )
            
            session.add(new_admin)
            await session.commit()
            print("🎉 Successfully created admin account!")
            print("   Email: admin@gmail.com")
            print("   Password: admin123")

if __name__ == "__main__":
    asyncio.run(seed_admin())