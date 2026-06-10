import os
from pathlib import Path
from typing import List

import pysftp, locale

import random

from aiogram.utils.keyboard import InlineKeyboardBuilder
from sqlalchemy import delete, and_, select
from sqlalchemy.ext.asyncio import AsyncSession

# from handlers.monts_dicts import month_get_digit, buts_list, translate_month, \
#     fromdigit_to_months, month_rus_to_eng_digit, weekday_translate, get_num_rus_month, \
#     month_get_digit_spec
from handlers.schedulers.weather import weather
from aiogram import types
from datetime import datetime
from calendar import monthrange
from geopy.geocoders import Nominatim
from loader import logger, bot
from utils.caldav_func import delete_event_request
from utils.db_api.db_quick_commands import select_days_db
from utils.db_api.schemas.user import engine, Archive, Books, Props


# locale.setlocale(
#     category=locale.LC_ALL,
#     locale="Russian"  # Note: do not use "de_DE" as it doesn't work
# )

async def greetings():
    day_greerings = ['❤︎', 'Здравствуйте! 🫶🏻', 'Привет!👋', 'Как дела?', "Добрый день! 🙋🏻‍♀️", "Добрый день! 🍀"]
    random_gr = random.randint(0, len(day_greerings)-1)
    tod_dict = {0: 'Доброй ночи!🌙', 1: 'Доброй ночи!🌙', 2: 'Доброй ночи!🌙',
                3: 'Доброй ночи!🌙', 4: 'Доброй ночи!🌙', 5: 'Доброе утро!☀️',
                6: 'Доброе утро!☀️', 7: 'Доброе утро!☀️', 8: 'Доброе утро!☀️',
                9: 'Доброе утро!☀️', 10: 'Доброе утро!☀️', 11: 'Доброе утро!☀️',
                12: day_greerings[random_gr], 13: day_greerings[random_gr], 14: day_greerings[random_gr],
                15: day_greerings[random_gr], 16: day_greerings[random_gr], 17: day_greerings[random_gr],
                18: 'Добрый вечер!🌆', 19: 'Добрый вечер!🌆', 20: 'Добрый вечер!🌆',
                21: 'Добрый вечер!🌆', 22: 'Добрый вечер!🌆', 23: 'Доброй ночи!🌙'}
    time_is = int(datetime.now().strftime('%H'))
    greet = tod_dict.get(time_is)
    return greet

async def congratulations():
    congr_dict = ['Отлчино! ✨', 'Супер! 🔥', 'Здорово!', 'Классно! ❤️', 'Успешно ⚡⚡⚡']
    do_random = random.randint(0, len(congr_dict)-1)
    congratulation = congr_dict[do_random]
    return congratulation

async def get_address_by_location(language="ru"):
    """This function returns an address as raw from a location
    will repeat until success"""
    # build coordinates string to pass to reverse() function
    # loop = asyncio.get_running_loop()
    # password_uncrypted = await loop.run_in_executor(None, ftp_add_user, id_user)
    app = Nominatim(user_agent='Mozilla firefox')
    # get_loc = await get_location_db()
    # latitude, longitude = get_loc.options.split(', ')[0], get_loc.options.split(', ')[1]
    latitude, longitude = '55.770864', '37.465705'
    latitude, longitude = '55.840123', '38.200705'
    coordinates = f"{latitude}, {longitude}"
    logger.debug(coordinates)
    # sleep for a second to respect Usage Policy
    # time.sleep(1)
    try:
        logger.debug(f'1')
        logger.debug(app.reverse(coordinates, language=language).address)
    except:
        return get_address_by_location()



async def set_autobook_date():
    prop = await select_prop('1') #автоматическое открытие записи в указанное время
    time = prop.options.split(';')[0]
    date = prop.options.split(';')[1]
    # scheduler.add_job(user_reminder, 'cron', day_of_week='mon-sun', hour=21, minute=30, end_date='2025-10-13', args=(time, date))

# async def open_book():
#     await sele

# async def cancel_limitations(name):
#     await reg_service_type(name_service, name_service, message.text)

async def admin_dates_time_schedule(month_digit: int, manual: bool):
    '''
    Функция предназначена для админа для создания окон
    :param month_digit: число месяца (1, 2, 3 и тд)

    :return: кнопки с датами и временами для удаления записей в указанном месяце
    '''
    # locale.setlocale(locale.LC_TIME, 'ru_RU')
    now = datetime.now()
    year_req = now.year if month_digit >= now.month else now.year + 1
    month_range = monthrange(year_req, month_digit)[1]
    exist_days = await select_days_db(year_req, month_digit)  # существующие даты с записями
    # name_month = datetime(year_req, month_digit, 1).strftime('%B')

    buttons = []
    logger.debug(f'exist_days {exist_days}')
    for i in range(1, month_range + 1):
        date_obj = datetime(year_req, month_digit, i)
        # weekday = await weekday_translate(date_obj.strftime("%A"))
        is_filled = " (заполнено)" if date_obj.strftime("%Y-%m-%d") in exist_days else ""

        # Формируем callback_data в формате 'YYYY-MM-DD'
        callback_data = date_obj.strftime('%Y-%m-%d')
        logger.debug(f'i i i {date_obj.strftime("%d %B %A")}')
        logger.debug(f'is filled {is_filled}')
        if manual is False:
            buttons.append([
                types.InlineKeyboardButton(
                    text=f'🗓️{date_obj.strftime("%d %B %A")}{is_filled}',
                    callback_data=f'a_c;{callback_data}'  # передаем дату в формате 'YYYY-MM-DD'
                )
            ])
        else:
            buttons.append([
                types.InlineKeyboardButton(
                    text=f'🗓️{date_obj.strftime("%d %B %A")}{is_filled}',
                    callback_data=f'2a_man;{callback_data}'  # передаем дату в формате 'YYYY-MM-DD'
                )
            ])

    buttons.append([types.InlineKeyboardButton(text='Отменить', callback_data='cancel')])

    keyboard = types.InlineKeyboardMarkup(inline_keyboard=buttons)
    return keyboard




async def admin_dates_delete_place(month_digit: int):
    '''
    Функция предназначена для админа для создания окон
    :param month_digit: число месяца (1, 2, 3 и тд)

    :return: кнопки с датами и временами для удаления записей в указанном месяце
    '''
    # locale.setlocale(locale.LC_TIME, 'ru_RU')
    builder = InlineKeyboardBuilder()
    now = datetime.now()
    year_req = now.year if month_digit >= now.month else now.year + 1
    month_range = monthrange(year_req, month_digit)[1]
    exist_days = await select_days_db(year_req, month_digit)  # существующие даты с записями
    # name_month = datetime(year_req, month_digit, 1).strftime('%B')

    buttons = []
    logger.debug(f'exist_days {exist_days}')
    for i in range(1, month_range + 1):
        date_obj = datetime(year_req, month_digit, i)
        # weekday = await weekday_translate(date_obj.strftime("%A"))
        is_filled = " (заполнено)" if date_obj.strftime("%Y-%m-%d") in exist_days else ""
        callback_data = date_obj.strftime('%Y-%m-%d')

        if is_filled == ' (заполнено)':
            builder.button(text=f'🗓️{date_obj.strftime("%d %B %A")}', callback_data=f'delUserTime;{callback_data}')


        # Формируем callback_data в формате 'YYYY-MM-DD'
        # logger.debug(f'{date_obj.strftime("%d %B %A")}')
        # buttons.append([
        #     types.InlineKeyboardButton(
        #         text=f'🗓️{date_obj.strftime("%d %B %A")}{is_filled}',
        #         callback_data=f'delUserTime;{callback_data}'  # передаем дату в формате 'YYYY-MM-DD'
        #     )
        # ])
    # buttons.append([types.InlineKeyboardButton(text='Отменить', callback_data='cancel')])
    builder.button(text='Отменить', callback_data='cancel')
    builder.adjust(2)
    # keyboard = types.InlineKeyboardMarkup(inline_keyboard=buttons)
    return builder.as_markup()


async def transfer_books_lines_to_arcive():
    # table, day = await current_month(), datetime.now().now().day
    date = datetime.now()
    logger.info(f'Перенос записей текущего дня {date.strftime("%d %B %Y")} в архив')
    await clean_line_day_by_id_day(date)

# async def text_goodbye(id_user, name_service, name, date, username):
#     # from utils.db_api.db_quick_commands import add_line_day_in_archive
#     builder = InlineKeyboardBuilder()
#     builder.button(text='🧠 Советы от нейросети', callback_data='get_advice')
#     # await bot.send_animation(id_user, animation='CgACAgQAAxkBAAKNL2ViUVcLKS1PMV-u1xPM8aRAHTluAALnBAACAri1U0WHhwiM9fsxMwQ',
#     #                          caption='Спасибо за посещение!', reply_markup=builder.as_markup())
#     await bot.send_message(id_user, 'Спасибо за посещение!', message_effect_id='5104841245755180586',
#                            reply_markup=builder.as_markup())
#     await bot.send_sticker(id_user, sticker='CAACAgIAAxkBAAEKmrxlOQyl4nVccZWN1CM1RkIy4PBm0QACIAADXQWCFspCDCNB8-5mMAQ')
#     await add_line_day_in_archive(id_user, date, username, name, name_service)
#     await delete_event_by_id_and_date(id_user, date)
#     # await clean_line_day_by_id_day(id_user, date)
#     # await bot.send_animation(id_user)
#     # logger.debug(scheduler.remove_job(f'goodbye_{time_goodbye.hour}:{time_goodbye.minute}_{id_user}'))
#     # add_scheduler.remove(f'goodbye_{time_goodbye.hour}:{time_goodbye.minute}_{id_user}')
#     # logger.debug(f'Прощалка пользователю id {id_user} {name} {username} успешно отправлена')
#
#     logger.info(f'Прощалка пользователю id {id_user} {name} {username} успешно отправлена')
#
# async def text_reminder(id_user: int, service: str, name: str, req_time: str, username: str, location: str):
#     logger.debug(f'req_time in text_reminder___ {req_time}')
#     weather_temp_mes_start, weather_preciption_start, weather_temp_mes_end = await weather(req_time, location)
#     text = (f'{await greetings()}, {name}!\n\nЧерез час у тебя назначена запись на {service}\n{weather_temp_mes_start} '
#             f'{weather_preciption_start}\n{weather_temp_mes_end}')
#     builder = InlineKeyboardBuilder()
#     builder.button(text='📞Связаться с мастером', url='https://t.me/example')
#     # builder.button(text='🌟Anastasi AI🌟', callback_data='Anastasi AI')
#     builder.button(text='🔀Проложить маршрут', callback_data='route')
#     builder.adjust(1)
#     await bot.send_message(id_user, text, message_effect_id='5046509860389126442', reply_markup=builder.as_markup())
#     # scheduler.remove_job(f'Hi_{time_reminder.hour}:{time_reminder.minute}_{id_user}')
#     # Scheduler_info.remove()
#     # scheduler.remove_job(f'Hi_{time_reminder.hour}:{time_reminder.minute}_{id_user}')
#     # add_scheduler.remove(f'Hi_{time_reminder.hour}:{time_reminder.minute}_{id_user}')
#     # logger.debug(f'Напоминание пользователю id {id_user} {name} {username} о записи за час успешно отправлена')
#     logger.info(f'Напоминание пользователю id {id_user} {name} {username} о записи за час успешно отправлена')
#
# async def add_line_day_in_archive(client_id, time: datetime, username, fullname, service_type):
#     async with AsyncSession(engine) as session:
#         stmt = Archive(user_id=int(client_id), time=time, username=username, name=fullname, service_type=service_type)
#         session.add(stmt)
#         await session.commit()
#         return True

# async def delete_event_by_id_and_date(id_user, date):
#     get_event = await select_slot(date, id_user)
#     try:
#         await delete_event_request(get_event.reminder_id, get_event.goodbye_id)
#     except Exception as e:
#         logger.warning(f'Ошибка удаления события в календаре в функции удаления события спустя 2 часа после начала записи {e}')
#     async with AsyncSession(engine) as session:
#         stmt = delete(Books).where(and_(Books.user_id == id_user, Books.date == date))
#         await session.execute(stmt)
#         await session.commit()
#         return True



async def check_procent_of_service(table_name, name, id, username):
    quantity_request_service_type, quantity_places = 0, 0
    avaible_days = await select_days_db(table_name)
    # чекаем количество мест по запрашиваемой услуге
    for day in avaible_days:
        options = await select_but(table_name, day)
        for service_type in options.service_type.split(';'):
            quantity_places += 1
            if service_type == name:
                quantity_request_service_type += 1
    if quantity_places != 0:
        logger.debug(f'NEW {quantity_request_service_type}/{quantity_places}*100 {quantity_request_service_type/quantity_places*100}')
        space_service_proc = (quantity_request_service_type / quantity_places) * 100
        services_types = await select_servicetypes()
        for ser_type in services_types:
            if ser_type.name == name:
                if ser_type.proportion_status is True:
                    logger.info(f'процент мест услуги {name} {space_service_proc}\nдопустимый процент {ser_type.proportion}')
                    if space_service_proc > ser_type.proportion:
                        logger.info(
                            f'Отказ пользователю id{id} @{username} в записи на {name} из-за достигнутого лимита в {ser_type.proportion}')
                        return True
    else:
        logger.info(f'Отсутствуют места на запрашиваемый месяц. Это запрос id {id} @{username} {name}')
        return False

# async def get_png_files():
#     png_files = []
#     path_to_files = Path(__file__).parent / 'backend' / 'media' / 'price'
#     logger.debug(f'path_to_files: {path_to_files}')
#     for file_name in os.listdir(path_to_files):
#         if file_name.endswith('.png'):
#             png_files.append(file_name)
#     return png_files

async def count_objects_in_folder(path):
    logger.debug(f'path {path}')
    all_objects = os.listdir(path)  # Получаем список всех объектов (файлы и папки)
    total_objects = len(all_objects)  # Подсчитываем общее количество объектов

    # Подсчитываем количество .png файлов
    png_files = [f for f in all_objects if f.endswith('.png')]

    return len(png_files)


async def get_text_location(longitude, latitude):
    # Создаем объект геокодера
    geolocator = Nominatim(user_agent="geoapi")

    # Координаты места (широта и долгота)
    # latitude = 55.8407
    # longitude = 38.1892

    # Получаем адрес по координатам
    #TODO: service timed out выдало от нижней строки. Нужно разобраться
    location = geolocator.reverse((latitude, longitude), language="ru")

    # Вывод адреса
    if location:
        print(f"Адрес: {location.address}")
    else:
        print("Адрес не найден.")
    return location.address


# if __name__ == '__main__':
#     asyncio.run(transfer_books_lines_to_arcive())
    # asyncio.run(bcrypt_hash_password())
    # asyncio.run(add_event())
    # asyncio.run(delete_event('86C45DA3-B2EB-42B5-B430-C073D64634A0'))
    # asyncio.run(ftp_add_user('ftp_add_user'))
    # asyncio.run(get_address_by_location())
    # asyncio.run(get_caldav_logs())