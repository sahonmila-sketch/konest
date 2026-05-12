import asyncio
from core.database import engine
from core.models import Base

async def create_tables():
    print("⏳ Ma'lumotlar bazasi jadvallari yaratilmoqda...")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("✅ Jadvallar muvaffaqiyatli yaratildi!")

if __name__ == "__main__":
    asyncio.run(create_tables())
