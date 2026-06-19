import os
import random
from datetime import datetime

from aiogram.utils.keyboard import InlineKeyboardBuilder
from sqlalchemy import and_, delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from data import config
from handlers.schedulers.weather import weather
from loader import bot, logger
from utils.caldav_func import delete_event_request
from utils.db_api.schemas.user import Archive, Books, Options, engine


async def select_option(option: int) -> Options:
    async with AsyncSession(engine) as session:
        stmt = select(Options).where(Options.id == option)
        result = await session.execute(stmt)
        return result.scalar_one_or_none()


async def greetings():
    day_greerings = ["Здравствуйте! 🫶🏻", "Привет!👋", "Как дела?", "Добрый день! 🙋🏻‍♀️", "Добрый день! 🍀"]
    random_gr = random.randint(0, len(day_greerings) - 1)
    tod_dict = {
        0: "Доброй ночи!🌙",
        1: "Доброй ночи!🌙",
        2: "Доброй ночи!🌙",
        3: "Доброй ночи!🌙",
        4: "Доброй ночи!🌙",
        5: "Доброе утро!☀️",
        6: "Доброе утро!☀️",
        7: "Доброе утро!☀️",
        8: "Доброе утро!☀️",
        9: "Доброе утро!☀️",
        10: "Доброе утро!☀️",
        11: "Доброе утро!☀️",
        12: day_greerings[random_gr],
        13: day_greerings[random_gr],
        14: day_greerings[random_gr],
        15: day_greerings[random_gr],
        16: day_greerings[random_gr],
        17: day_greerings[random_gr],
        18: "Добрый вечер!🌆",
        19: "Добрый вечер!🌆",
        20: "Добрый вечер!🌆",
        21: "Добрый вечер!🌆",
        22: "Добрый вечер!🌆",
        23: "Доброй ночи!🌙",
    }
    time_is = int(datetime.now().strftime("%H"))
    greet = tod_dict.get(time_is)
    return greet


async def select_slot(date: datetime, user_id: int) -> Books:
    """
    Опции к выбранному месту (слоту)

    :param date: datetime объект по которому будет вести поиск
    :param user_id: id пользователя по которому будет вестись поиск
    """
    async with AsyncSession(engine) as session:
        stmt = select(Books).where(and_(Books.date == date, Books.user_id == user_id))
        result = await session.execute(stmt)
        return result.scalar_one_or_none()


async def text_goodbye(id_user, name_service, name, date, username):
    # from utils.db_api.db_quick_commands import add_line_day_in_archive
    builder = InlineKeyboardBuilder()
    builder.button(text="🧠 Советы от нейросети", callback_data="get_advice")
    # await bot.send_animation(id_user, animation='CgACAgQAAxkBAAKNL2ViUVcLKS1PMV-u1xPM8aRAHTluAALnBAACAri1U0WHhwiM9fsxMwQ',
    #                          caption='Спасибо за посещение!', reply_markup=builder.as_markup())
    await bot.send_message(
        id_user, "Спасибо за посещение!", message_effect_id="5104841245755180586", reply_markup=builder.as_markup()
    )
    stickers_prop = await select_option(2)
    if stickers_prop is not None and stickers_prop.status is True:
        await bot.send_sticker(
            id_user, sticker="CAACAgIAAxkBAAEKmrxlOQyl4nVccZWN1CM1RkIy4PBm0QACIAADXQWCFspCDCNB8-5mMAQ"
        )
    await add_line_day_in_archive(id_user, date, username, name, name_service)
    await delete_event_by_id_and_date(id_user, date)

    logger.info(f"Прощалка пользователю id {id_user} {name} {username} успешно отправлена")


async def text_reminder(id_user: int, service: str, name: str, req_time: str, username: str, location: str):
    logger.debug(f"req_time in text_reminder___ {req_time}")
    forecast = await weather(req_time, location) if config.ENABLE_WEATHER else None
    if forecast:
        weather_temp_mes_start, weather_preciption_start, weather_temp_mes_end = forecast
        text = (
            f"{await greetings()}, {name}!\n\nЧерез час у тебя назначена запись на {service}\n{weather_temp_mes_start} "
            f"{weather_preciption_start}\n{weather_temp_mes_end}"
        )
    else:
        text = f"{await greetings()}, {name}!\n\nЧерез час у тебя назначена запись на {service}"
    builder = InlineKeyboardBuilder()
    builder.button(
        text="📞Связаться с мастером", url=f"https://t.me/{os.getenv('MASTER_TELEGRAM', 'example').lstrip('@')}"
    )
    # builder.button(text='🌟Anastasi AI🌟', callback_data='Anastasi AI')
    builder.button(text="🔀Проложить маршрут", callback_data="route")
    builder.adjust(1)
    await bot.send_message(id_user, text, message_effect_id="5046509860389126442", reply_markup=builder.as_markup())
    # scheduler.remove_job(f'Hi_{time_reminder.hour}:{time_reminder.minute}_{id_user}')
    # Scheduler_info.remove()
    # scheduler.remove_job(f'Hi_{time_reminder.hour}:{time_reminder.minute}_{id_user}')
    # add_scheduler.remove(f'Hi_{time_reminder.hour}:{time_reminder.minute}_{id_user}')
    # logger.debug(f'Напоминание пользователю id {id_user} {name} {username} о записи за час успешно отправлена')
    logger.info(f"Напоминание пользователю id {id_user} {name} {username} о записи за час успешно отправлена")


async def add_line_day_in_archive(client_id, time: datetime, username, fullname, service_type):
    async with AsyncSession(engine) as session:
        stmt = Archive(user_id=int(client_id), time=time, username=username, name=fullname, service_type=service_type)
        session.add(stmt)
        await session.commit()
        return True


async def delete_event_by_id_and_date(id_user, date):
    get_event = await select_slot(date, id_user)
    if get_event is not None:
        try:
            await delete_event_request(get_event.event_uid, get_event.todo_uid)
        except Exception as e:
            logger.warning(
                f"Ошибка удаления события в календаре в функции удаления события спустя 2 часа после начала записи {e}"
            )
    async with AsyncSession(engine) as session:
        stmt = delete(Books).where(and_(Books.user_id == id_user, Books.date == date))
        await session.execute(stmt)
        await session.commit()
        return True
