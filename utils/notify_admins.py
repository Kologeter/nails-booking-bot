import os

from data.config import admins_id
from loader import logger
from utils.db_api.db_quick_commands import select_blacklist


async def on_startup_notify() -> None:
    from loader import bot

    try:
        text = "bot was started!"
        logger.debug(f"admin {admins_id}")
        await bot.send_message(chat_id=int(os.getenv("ADMIN_CHAT_ID", "0")), text=text)
    except Exception as err:
        logger.debug(f"Не удалось отправить стартовое уведомление администратору: {err}")


async def blacklist_users():
    user_list = []
    for user in await select_blacklist():
        user_list.append(user)
    return user_list
