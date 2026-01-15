import asyncio
from src.db.session import get_db
from src.db.models import User, UserRole
from sqlmodel import select

async def make_admin():
    async for session in get_db():
        # Find the verified user
        stmt = select(User).where(User.email == "verified@example.com")
        result = await session.execute(stmt)
        user = result.scalar_one_or_none()
        
        if user:
            print(f"Found user: {user.email} (Role: {user.role})")
            user.role = UserRole.ADMIN.value
            user.is_superuser = True
            session.add(user)
            await session.commit()
            await session.refresh(user)
            print(f"Updated user: {user.email} to Role: {user.role}")
        else:
            print("User verified@example.com not found")

if __name__ == "__main__":
    asyncio.run(make_admin())
