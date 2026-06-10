import asyncio
import os
from typing import List

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine

# from handlers.schedulers.tech_func import admins_id
from dotenv import load_dotenv

from utils.db_api.schemas.user import Props

load_dotenv()

BOT_TOKEN = str(os.getenv("BOT_TOKEN"))


def _flag(name: str) -> bool:
    return os.getenv(name, 'false').strip().lower() in ('1', 'true', 'yes', 'on')


# Опциональные интеграции — по умолчанию выключены, ядро (запись + напоминания) работает без них.
ENABLE_CALDAV = _flag('ENABLE_CALDAV')    # синхронизация записей с CalDAV-календарём (Radicale)
ENABLE_WEATHER = _flag('ENABLE_WEATHER')  # прогноз погоды в напоминаниях (AccuWeather)
ENABLE_AI = _flag('ENABLE_AI')            # советы/дизайн от нейросети (OpenAI)

async def admins_id() -> List[int]:
    host, password, database, user, schema = map(os.getenv, ['HOST', 'PASSWORD', 'DATABASE', 'USER', 'SCHEMA'])

    engine = create_async_engine(f"postgresql+asyncpg://{user}:{password}@{host}/{database}")
    admins_id_res = []
    async with AsyncSession(engine) as session:
        stmt = select(Props.options).where(Props.id == 5)
        result = await session.execute(stmt)
        for row in result.fetchall():
            print('row', row[0])
            for admin_id in row[0].split(';'):
                if admin_id:
                    admins_id_res.append(int(admin_id))
            # admins_id_res.append(int(row[0]))
        # admin_ids = [row[0] for row in result.fetchall()]  # Извлечение всех айди админов
        print(f'admins_id {admins_id_res}')
        return admins_id_res

# admins_id = asyncio.run(admins_id())
# loop = asyncio.get_event_loop()
# admins_id = loop.run_until_complete(admins_id())

# admins_id = await admins_id()

# admins_id_env = os.getenv("ADMINS_ID")
# admins_id = [int(admin_id.strip()) for admin_id in admins_id_env.split(',') if admin_id.strip()]
logs = False