import asyncio, logging, locale
import os
from typing import List

from sqlalchemy import select
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession

from handlers.admin_record_user import admin_record_user
from handlers.commands import text_commands
# from handlers.schedulers.schedulers import get_clients_today_scheduler_reminder
from loader import *
from handlers.admins.admin_commands import admin_commands_router
from handlers.admins.admin_text_commands import admin_text_com_router
from handlers.states import states_router
from handlers.operations_status import typying
from handlers.states_admin import admin_states_router
from utils.db_api.db_quick_commands import create_options_startup, create_tables, create_props_startup, \
    set_reminders_and_goodbye, scheduler
from utils.db_api.schemas.user import create_schema_if_not_exists, Props


# async def on_startup(bot):
#     from utils.notify_admins import on_startup_notify
#     await on_startup_notify(bot)
#     await create_tables()
#     await set_reminders_and_goodbye()
#     # await get_clients_today_scheduler_reminder()
#     # await create_test_base()
#     # await get_clients_today_scheduler_goodbye()
#     await create_props_startup() # Потом врубить
#     await create_options_startup() # Потом врубить
#     # await create_partners_types()
#
#     # await bot.set_webhook(BASE_WEBHOOK_URL)
#     # asyncio.Task(scheduler())
#     # asyncio.create_task(scheduler())
#     # for admin in config.admins_id:
#     #     await bot.send_message(admin, f'Telegram servers now send updates to {BASE_WEBHOOK_URL}. Bot is online')
#     # logger.debug(f'Telegram servers now send updates to {BASE_WEBHOOK_URL}. Bot is online')
#
#     from utils.set_bot_commands import set_default_commands
#     await set_default_commands(bot)
#     logger.info("Бот запущен!")

async def on_startup(bot):
    from utils.notify_admins import on_startup_notify
    from utils.set_bot_commands import set_default_commands
    # Создаём таблицы и наполняем справочники (идемпотентно)
    await create_tables()
    await create_props_startup()
    await create_options_startup()
    # Восстанавливаем напоминания/прощания для будущих записей после рестарта
    await set_reminders_and_goodbye()
    await set_default_commands(bot)
    dp.include_routers(
        text_commands,
        typying,
        admin_record_user,
        admin_commands_router,
        admin_text_com_router,
        admin_states_router,
        states_router
    )
    await on_startup_notify(bot)
    logger.info('Бот запущен (polling)')

async def main():
    from loader import bot, scheduler
    # Импорт регистрирует cron ежедневной рассылки на общий планировщик
    import handlers.schedulers.schedulers  # noqa: F401
    await on_startup(bot)
    scheduler.start()
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == '__main__':
    asyncio.run(main())