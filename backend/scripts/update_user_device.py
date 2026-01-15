import asyncio
from src.db.session import get_db
from src.db.models import User
from sqlmodel import select

async def update_device_id():
    async for session in get_db():
        # Find the verified user
        stmt = select(User).where(User.email == "verified@example.com")
        result = await session.execute(stmt)
        user = result.scalar_one_or_none()
        
        if user:
            print(f"Found user: {user.email} with device_id: {user.device_id}")
            user.device_id = "redmi 14"
            session.add(user)
            await session.commit()
            await session.refresh(user)
            print(f"Updated user: {user.email} to new device_id: {user.device_id}")
        else:
            print("User verified@example.com not found")

if __name__ == "__main__":
    asyncio.run(update_device_id())
