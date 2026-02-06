import asyncio
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

from app.config import BOT_TOKEN
from app.db import engine
from app.models import Base
from app.handlers import all_routers
from app.seed_products import seed_products_if_empty


async def on_startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    # ✅ CSV -> DB seed
    from app.seed import seed_products_from_csv
    await seed_products_from_csv("products_seed.csv")

async def main():
    await on_startup()

    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher(storage=MemoryStorage())

    for r in all_routers:
        dp.include_router(r)    

    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
