import asyncio
from sqlalchemy import select
from src.db.session import async_session_factory
from src.db.models import User

async def main():
    async with async_session_factory() as session:
        result = await session.execute(select(User))
        users = result.scalars().all()
        
        print(f"Total Users Found: {len(users)}")
        print("-" * 50)
        for user in users:
            print(f"ID: {user.id}")
            print(f"Email: {user.email}")
            print(f"Name: {user.name}")
            print(f"Device ID: {user.device_id}")
            print(f"Active: {user.is_active}")
            print("-" * 50)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except Exception as e:
        print(f"Error checking users: {e}")
