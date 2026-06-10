import os

from loader import logger
from utils.db_api.db_quick_commands import select_blacklist
from aiogram import Dispatcher, types

from data.config import admins_id


async def on_startup_notify(call: types.Message):
    # from aiogram import Dispatcher, types
    # from aiogram.types.message import Message
    from loader import bot
    try:
        text = 'bot was started!'
        logger.debug('admin {}'.format(admins_id))
        await bot.send_message(chat_id=int(os.getenv('ADMIN_CHAT_ID', '0')), text=text)
        # await bot.answer(chat_id=admin, text=text)
    except Exception as err:
        logger.debug(f'Не удалось отправить стартовое уведомление администратору: {err}')
    # except Exception as e:
    #     await bot.send_message(call.from_user.id, e)

async def blacklist_users():
    user_list = []
    for user in await select_blacklist():
        user_list.append(user)
    return user_list