import os
import uuid
from collections import defaultdict
from datetime import datetime, timedelta

import aiogram
from dateutil.relativedelta import relativedelta
from sqlalchemy import and_, delete, desc, func, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from data.config import admins_id
from handlers.chanel import send_telegram
from handlers.monts_dicts import translate_month, weekday_translate

# from handlers.schedulers.schedulers import scheduler
from handlers.schedulers.text_user_handle import text_goodbye, text_reminder
from loader import bot, logger, scheduler
from utils.caldav_func import delete_event_request, new_sftp_user
from utils.db_api.schemas.user import (
    Archive,
    Base,
    Books,
    Images,
    Messages,
    Options,
    Partners,
    Props,
    ServiceType,
    User,
    async_session,
    awaiting_users,
    data_autobook,
    engine,
)

MASTER_ID = int(os.getenv("MASTER_ID", "0"))

# locale.setlocale(
#     category=locale.LC_ALL,
#     locale="Russian"  # Note: do not use "de_DE" as it doesn't work
# )


async def get_async_session() -> AsyncSession:
    async with async_session() as session:
        yield session


# async def count_unique_records(table, i):
#     async with engine.connect() as conn:


async def count_unique_records(table, i):
    async with engine.connect() as conn:
        count = await conn.scalar(select([func.count()]).select_from(table).where(table.columns.date == str(i)))
        logger.debug(count)


async def count_time_in_dates(table, date, time):
    async with async_session() as session:
        query = select()
        stmt = select(table).filter(table.date == date)
        stmt = await session.execute(stmt)
        results = list(stmt)
        logger.debug(f"stmt {results}")
        for row in results:
            logger.debug(row.time)
        logger.debug(len(results))
        return len(results)
        # stmt = select(table).where(table.date == user_id)
        # result = await session.execute(stmt)
        # return result.scalar_one_or_none()


async def record_phone(message):
    async with AsyncSession(engine) as session:
        logger.debug(f"message_from_userid {message.from_user.id}\nphone {message.contact.phone_number}")
        update_phone = update(User).where(User.id == message.from_user.id).values(phone=message.contact.phone_number)
        await session.execute(update_phone)
        await session.commit()


async def select_dates():
    async with AsyncSession(engine) as session:
        stmt = select(Books.date).distinct()
        result = await session.execute(stmt)
        dates = result.scalars().all()
        # return dates
    for date in dates:
        print(f"date {date.date()}")


async def get_clients_all():
    notes = defaultdict(list)
    async with AsyncSession(engine) as session:
        stmt = select(Books).order_by(Books.date.asc())
        result = await session.execute(stmt)
        clients = result.scalars().all()

        for row in clients:
            date_str = f"🗓️ {row.date.strftime('%d %B')}"
            time_str = row.date.strftime("%H:%M")

            if row.user_id is not None:
                user = await select_user(row.user_id)
                username = f"@{row.username}" if row.username else ""
                phone = user.phone if user.phone else ""
                phone_part = f"📞 {phone}" if phone else ""
                notes[date_str].append(f"🕑{time_str}: {username} {phone_part}: {user.name} {row.service_type}")

    # Формируем итоговую строку
    formatted_notes = []
    for date, entries in notes.items():
        formatted_notes.append(f"<b>{date}</b>\n" + "\n".join(entries))

    return "\n➖➖➖➖➖➖➖➖➖➖➖➖➖➖\n".join(formatted_notes)


async def get_clients_with_spaces():
    notes = []
    async with AsyncSession(engine) as session:
        stmt = select(Books).order_by(Books.date.asc())

        # Выполняем запрос асинхронно
        result = await session.execute(stmt)

        # Извлекаем все строки
        clients = result.scalars().all()

        # return clients
        for row in clients:
            if row.user_id == None:
                notes.append(f"🗓️ {row.date.strftime('%d %B')} 🕑{row.date.strftime('%H:%M')}")
    notes = str("\n".join(notes))
    return notes


async def turn_on_off_booking(id):
    async with AsyncSession(engine) as session:
        req = await session.get(Options, id)
        # req = await select_option(id)
        if req.status is True:
            req.status = False
        else:
            req.status = True
        await session.execute(stmt)
        await session.commit()


async def select_days_db(year: int, month_digit: int) -> list[dict]:
    """
    This function retrieves the number of slots for a given year and month.

    Parameters:
    year (int): The year for which to determine the number of slots.
    month_digit (int): The month number for which to determine the number of slots.

    Returns:
    List[int]: A list of unique id_day values representing the number of slots for the given year and month.
    """
    # date_str = datetime.datetime.strptime(year, month_digit)
    start_date = datetime(year, month_digit, 1)
    if month_digit == 12:
        end_date = datetime(year + 1, 1, 1)
    else:
        end_date = datetime(year, month_digit + 1, 1)

    async with AsyncSession(engine) as conn:
        # Строим запрос для получения записей между start_date и end_date
        stmt = (
            select(Books.id, Books.date)
            .where((Books.date >= start_date) & (Books.date < end_date))
            .distinct()
            .order_by(Books.date)
        )

        result = await conn.execute(stmt)
        rows = result.fetchall()

        # Extract the list of id and corresponding day of the week
        days = [row[1].strftime("%Y-%m-%d") for row in rows]
    logger.debug(f"days in quick_com {days}")
    return days


async def select_days_for_choosing_places(date: datetime):
    start_date = datetime(date.year, date.month, 1)
    if date.month == 12:
        end_date = datetime(date.year + 1, 1, 1)
    else:
        end_date = datetime(date.year, date.month + 1, 1)

    async with AsyncSession(engine) as conn:
        # Строим запрос для получения записей между start_date и end_date
        stmt = (
            select(Books.id, Books.date, Books.fullname)
            .where((Books.date >= start_date) & (Books.date < end_date))
            .distinct()
            .order_by(Books.date)
        )

        result = await conn.execute(stmt)
        rows = result.fetchall()

        # Extract the list of id and corresponding day of the week
        days = [row[1].strftime("%Y-%m-%d") for row in rows]
        fullnames = [row[2] for row in rows]

        # for row in rows:
        #     if row[4] != None:

    logger.debug(f"days in quick_com {days}\nfullnames in quick_com {fullnames}")
    return days, fullnames


async def select_books_by_user_id(user_id: int):
    """
    Получить свойства, параметры по id пользователя

    :param user_id: int
    """
    async with AsyncSession(engine) as session:
        stmt = select(Books).where(Books.user_id == user_id)
        result = await session.execute(stmt)
        return result.scalars().all()


async def select_date(date: datetime):
    """
    Получить свойства, параметры по дате

    :param date: datetime
    """
    # async with AsyncSession(engine) as session:
    #     stmt = select(Books).where(Books.date == date)
    #     result = await session.execute(stmt)
    #     return result.scalar_one_or_none()
    async with AsyncSession(engine) as session:
        date_start = datetime(date.year, date.month, date.day)
        date_end = date_start + timedelta(days=1)  # Следующий день для поиска интервала
        query = select(Books).where(and_(Books.date >= date_start, Books.date < date_end))
        result = await session.execute(query)

        # Извлекаем объекты
        books = result.scalars().all()
        logger.debug(f"books {books}")
        return books


async def select_day_time_and_users(date: datetime):
    books_dict = []
    async with AsyncSession(engine) as session:
        date_start = datetime(date.year, date.month, date.day)
        date_end = date_start + timedelta(days=1)  # Следующий день для поиска интервала
        query = select(Books).where(and_(Books.date >= date_start, Books.date < date_end))
        result = await session.execute(query)

        # Извлекаем объекты
        books = result.scalars().all()

        for book in books:
            books_dict.append(book.date.strftime("%H:%M"))

        logger.debug(f"books {books}")
        return books_dict, books


async def select_day_without_time_and_users(date: datetime):
    """
    Получить список времени (%H:%M) от даты '%Y-%m-%d' и где уже юзер записан

    :param date: datetime объект
    """
    books_dict, books_fullnames = [], []
    async with AsyncSession(engine) as session:
        # Приводим дату к формату '%Y-%m-%d' (без времени)
        date_start = datetime(date.year, date.month, date.day)
        date_end = date_start + timedelta(days=1)  # Следующий день для поиска интервала

        # Создаем запрос на выбор объектов Book по дате (без учета времени)
        query = select(Books).where(and_(Books.date >= date_start, Books.date < date_end, Books.user_id != None))
        # Выполняем запрос
        result = await session.execute(query)

        # Извлекаем объекты
        books = result.scalars().all()

        for book in books:
            logger.debug(f"book.date.strftime {book.date.strftime('%H:%M')}")
            books_dict.append(book.date.strftime("%H:%M"))
            books_fullnames.append(book.fullname)

        logger.debug(f"books in db_quick {books}\nbooks_dict {books_dict}")

        # return books_dict, books
        return books_dict


# async def select_days_all(date: datetime):
#     async with AsyncSession(engine) as session:


async def select_users_from_awaiting_users():
    async with AsyncSession(engine) as session:
        query = select(awaiting_users)
        result = await session.execute(query)
        users = result.scalars().all()
        return users


async def count_canceletion_books():
    async with AsyncSession(engine) as session:
        qnt_cancel = 0
        users = await select_users()
        for user in users:
            qnt_cancel = qnt_cancel + int(user.quantity_canceletion)
        return qnt_cancel


# async def check_user_awaiting_and_user_have_book(user_id, id_user_have_book):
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


async def select_todays_users():
    now_date = datetime.now()  # Текущее время
    one_day_ago = now_date - timedelta(days=1)  # Время 24 часа назад

    async with AsyncSession(engine) as session:
        # async with session.begin():  # Управление транзакцией
        stmt = select(Books).where(Books.date == one_day_ago)
        result = await session.execute(stmt)
        return result.scalars().all()


async def delete_space(date: datetime, user_id: int | None, hard_wipe: bool):
    """
    Удаление места
    :param date: datetime объект. Место, которое нужно удалить или очистить
    :param user_id: id пользователя, для которого нужно удалить или очистить место
    :param hard_wipe: bool, если True, удаляет слот, иначе очищает только user_id и причастное к нему
    """
    async with AsyncSession(engine) as session:
        table_prop = await select_slot(date, user_id)
        try:
            await delete_event_request(table_prop.event_uid, table_prop.todo_uid)
        except Exception as e:
            logger.info(f"Ошибка удаления записи из календаря пользователя {user_id} {e}")
            # await bot.send_message(MASTER_ID, f'Ошибка удаления записи из календаря пользователя {user_id}')
        if hard_wipe is False:
            try:
                scheduler.remove_job(table_prop.reminder_id)
            except Exception as e:
                print(f"Ошибка при удалении напоминания или прощания за час {e}")
            try:
                scheduler.remove_job(table_prop.goodbye_id)
            except Exception as e:
                logger.error(f"Ошибка при прощании {e}")
            delete_str = (
                update(Books)
                .where(and_(Books.date == date, Books.user_id == user_id))
                .values(
                    user_id=None,
                    username=None,
                    fullname=None,
                    phone=None,
                    service_type=None,
                    event_uid=None,
                    alarm_uid=None,
                    todo_uid=None,
                    reminder_id=None,
                    goodbye_id=None,
                )
            )
            await session.execute(delete_str)
        else:
            delete_str = delete(Books).where(and_(Books.date == date, Books.user_id == user_id))
            await session.execute(delete_str)
        await session.commit()
        # try:
        #     add_scheduler.remove(f'goodbye_{date}_{user_id}')
        # except Exception as e:
        #     logger.error(f'Ошибка при удалении напоминания за час {e}')
        #     pass


async def delete_id_awaiting_users(id):
    async with AsyncSession(engine) as session:
        # Удалить строки с заданным значением в столбце client_id_one
        # delete_query = session.q(awaiting_users).
        # delete_query = delete(awaiting_users).where(awaiting_users.id == id)
        stmt = delete(awaiting_users).where(awaiting_users.id == int(id))
        # stmt = data_autobook
        await session.execute(stmt)
        await session.commit()
        return True
        # await session.execute(delete_query)
        # await session.commit()


async def select_free_spaces_with_time(date: str) -> list[datetime]:
    """
    Получение дат с временем для выдачи пользователям

    :param date: дата в формате %Y %d %B %A
    """
    # Устанавливаем локаль для корректного разбора даты на русском языке

    date_str = datetime.strptime(date, "%Y %d %B %A")  # изменил на более стандартный формат

    free_spaces = []

    async with AsyncSession(engine) as session:
        # Получаем только даты без времени, но с учетом времени
        stmt = select(Books).where(
            and_(
                Books.date >= date_str,
                Books.date < date_str.replace(hour=23, minute=59, second=59),
                Books.user_id == None,
            )
        )
        rows = await session.execute(stmt)

        # Добавляем даты в список
        for row in rows.scalars():
            free_spaces.append(row.date)

    return free_spaces


async def get_png_files_from_db(photo_type: str):
    async with AsyncSession(engine) as session:
        stmt = select(Images).where(Images.image_type == photo_type)
        result = await session.execute(stmt)
        return result.scalars().all()


async def select_free_spaces(ban_next_month: bool):
    current_date = datetime.now()
    free_spaces = []

    async with AsyncSession(engine) as session:
        next_month_start = (current_date + relativedelta(months=1)).replace(
            day=1, hour=0, minute=0, second=0, microsecond=0
        )
        # Условие для выбора дат
        condition = Books.date >= current_date

        if ban_next_month:
            condition = and_(condition, Books.date < next_month_start)

        condition = and_(condition, Books.user_id.is_(None))
        stmt = select(Books.date).where(condition)

        # Выполнение запроса
        result = await session.execute(stmt)
        free_spaces = [row[0] for row in result.fetchall()]  # Используем списковое включение

    return free_spaces


async def get_client_for_date(date: datetime):
    logger.debug(f"datetime in func {date.date()}")
    res = []
    async with AsyncSession(engine) as session:
        stmt = select(Books).where(func.date(Books.date) == date.date()).order_by(Books.date.asc())
        result = await session.execute(stmt)
        result = result.scalars().all()

        for row in result:
            if row.user_id is not None:
                user = await select_user(row.user_id)
                res.append(f"<b>🕑{row.date.strftime('%H:%M')}</b> {user.name} 📞{user.phone} {row.service_type}")

    if not res:
        return ""

    return "\n".join(res)


async def get_clients_for_tomorrow_reminder(date: datetime):
    """
    Возвращает клиентов для уведомления о бронировании на завтра.
    """
    from datetime import time

    logger.debug(f"datetime in func {date.date()}")
    res, services, hours, usernames = [], [], [], []
    async with AsyncSession(engine) as session:
        start_datetime = datetime.combine(date.date(), time.min)
        end_datetime = datetime.combine(date.date(), time.max)

        query = select(Books).where(and_(Books.date >= start_datetime, Books.date <= end_datetime))

        result = await session.execute(query)
        # return result.scalars().all()
        # result = await session.execute(stmt)
        result = result.scalars().all()
        logger.debug(f"result {result}")
        for row in result:
            if row.user_id is not None:
                res.append(row.user_id)
                services.append(row.service_type)
                hours.append(row.date.strftime("%H:%M"))
                usernames.append(row.username)
    # res = str('\n'.join(res))
    logger.debug(f"res {res}\nservices {services}\nhours {hours}")
    return res, services, hours, usernames


async def get_clients_for_reminder():
    """
    Возвращает клиентов для уведомления о бронировании на завтра.
    """
    now_date = datetime.now()
    logger.debug(f"date_tomorrow in func {now_date.date()}")
    res, services, hours, usernames = [], [], [], []
    async with AsyncSession(engine) as session:
        stmt = select(Books).where(func.date(Books.date) == now_date.date()).order_by(Books.date.asc())
        result = await session.execute(stmt)
        result = result.scalars().all()

        for row in result:
            if row.username is None and row.user_id != None:
                res.append(row.user_id)
                services.append(row.service_type)
                hours.append(row.date.strftime("%H:%M"))
                usernames.append(row.username)
    return res, services, hours, usernames


async def data_base_book_user(date: datetime, name_service: str, message: aiogram.types.CallbackQuery):
    """
    Функция для записи пользователя на существующий слот (место) услуги в базе данных.

    :param date: Дата и время бронирования в формате '%Y-%m-%d %H:%M:%S'. Пример: '25 September Monday 15:30'.
    :param name_service: Название услуги, на которую производится запись.
    :param message: Объект сообщения пользователя (типа `types.Message`), содержащий информацию о пользователе (username, fullname, user_id).

    :return: Словарь с информацией о бронировании, включая:
        - date: Дата бронирования
        - service_type: Название услуги
        - add_event_name: Полное имя пользователя
        - add_event_username: Username пользователя
        - event_uid_var: Уникальный идентификатор события
        - todo_uid_var: Уникальный идентификатор задачи
        - second_alarm_uid: Уникальный идентификатор второго напоминания
        - daily_reminder_alarm_uid: Уникальный идентификатор ежедневного напоминания

    Функция выполняет следующие шаги:
    1. Преобразует строку даты в объект `datetime`.
    2. Извлекает информацию о доступных слотах на указанную дату.
    3. Генерирует уникальные идентификаторы (UID) для событий, задач и напоминаний.
    4. Обновляет запись пользователя в базе данных с информацией о бронировании.
    5. Обновляет количество бронирований у пользователя.
    6. Коммитит изменения в базе данных и возвращает информацию о бронировании.

    Исключения:
    - В случае некорректного формата даты или ошибки при работе с базой данных, может быть выброшено исключение.
    """
    # Создаем UIDs
    event_uid_var, todo_uid_var, alarm_uid_var, second_alarm_uid, daily_reminder_alarm_uid = (
        uuid.uuid1(),
        uuid.uuid1(),
        uuid.uuid1(),
        uuid.uuid1(),
        uuid.uuid1(),
    )
    # date = datetime.strptime(date, '%Y-%m-%d %H:%M:%S')
    async with AsyncSession(engine) as session:
        # Получаем данные о таблице
        # table_props = await select_but(date)

        # Создание запросов на обновление
        existing_booking = await session.execute(select(Books).where(and_(Books.date == date, Books.user_id != None)))
        booking_result = existing_booking.scalar()

        # Если запись уже существует, то прерываем операцию
        if booking_result:
            # await bot.send_message(message.from_user.id, 'К сожалению, место занято. Кто-то оказался быстрее')
            return False
        info_reminder = scheduler.add_job(
            text_reminder,
            "date",
            run_date=date - timedelta(hours=1),
            args=(
                message.from_user.id,
                name_service,
                message.from_user.full_name,
                date,
                message.from_user.username,
                await get_location_db(),
            ),
        )
        goodbye_reminder = scheduler.add_job(
            text_goodbye,
            "date",
            run_date=date + timedelta(hours=2),
            args=(message.from_user.id, name_service, message.from_user.full_name, date, message.from_user.username),
        )
        add_user = (
            update(Books)
            .where(Books.date == date)
            .values(
                username=message.from_user.username,
                fullname=message.from_user.full_name,
                service_type=name_service,
                user_id=message.from_user.id,
                event_uid=event_uid_var,
                alarm_uid=alarm_uid_var,
                todo_uid=todo_uid_var,
                reminder_id=info_reminder.id,
                goodbye_id=goodbye_reminder.id,
            )
        )

        # Обновляем количество бронирований
        qnt_books = await select_user(message.from_user.id)
        add_quantity = update(User).where(User.id == message.from_user.id).values(books=qnt_books.books + 1)

        # Выполняем запросы и коммитим изменения
        await session.execute(add_user)
        await session.execute(add_quantity)
        await session.commit()

        # Возвращаем информацию о бронировании
        user_props = await select_user(message.from_user.id)
        # existing_booking = await session.execute(select(Books).where(and_(Books.date == date, Books.user_id != None)))
        # get_id_req = await session.execute(select(Books).where(and_i(Books.date == date, Books.user_id != None)))

        return {
            "date": date,
            "service_type": name_service,
            "add_event_name": user_props.name,
            "add_event_username": user_props.username,
            "event_uid_var": event_uid_var,
            "todo_uid_var": todo_uid_var,
            "alarm_uid_var": alarm_uid_var,
            "second_alarm_uid": second_alarm_uid,
            "daily_reminder_alarm_uid": daily_reminder_alarm_uid,
        }


async def data_base_book_user_by_admin(date: datetime, name_service: str, username, name, user_id: int):
    """
    Функция для записи пользователя на существующий слот (место) администратором.

    :param date: Дата и время бронирования в формате '%Y-%m-%d %H:%M:%S'. Пример: '25 September Monday 15:30'.
    :param name_service: Название услуги, на которую производится запись.
    :param username: Объект сообщения пользователя (типа `types.Message`), содержащий информацию о пользователе (username, fullname, user_id).
    :param name: Имя пользователя.
    :param user_id: ID пользователя.

    :return: Словарь с информацией о бронировании, включая:
        - date: Дата бронирования
        - service_type: Название услуги
        - add_event_name: Полное имя пользователя
        - add_event_username: Username пользователя
        - event_uid_var: Уникальный идентификатор события
        - todo_uid_var: Уникальный идентификатор задачи
        - second_alarm_uid: Уникальный идентификатор второго напоминания
        - daily_reminder_alarm_uid: Уникальный идентификатор ежедневного напоминания

    Функция выполняет следующие шаги:
    1. Преобразует строку даты в объект `datetime`.
    2. Извлекает информацию о доступных слотах на указанную дату.
    3. Генерирует уникальные идентификаторы (UID) для событий, задач и напоминаний.
    4. Обновляет запись пользователя в базе данных с информацией о бронировании.
    5. Обновляет количество бронирований у пользователя.
    6. Коммитит изменения в базе данных и возвращает информацию о бронировании.

    Исключения:
    - В случае некорректного формата даты или ошибки при работе с базой данных, может быть выброшено исключение.
    """
    # Создаем UIDs
    event_uid_var, todo_uid_var, alarm_uid_var, second_alarm_uid, daily_reminder_alarm_uid = (
        uuid.uuid1(),
        uuid.uuid1(),
        uuid.uuid1(),
        uuid.uuid1(),
        uuid.uuid1(),
    )
    # date = datetime.strptime(date, '%Y-%m-%d %H:%M:%S')
    async with AsyncSession(engine) as session:
        # Получаем данные о таблице
        # table_props = await select_but(date)

        # Создание запросов на обновление
        existing_booking = await session.execute(select(Books).where(and_(Books.date == date, Books.user_id != None)))
        booking_result = existing_booking.scalar()

        # Если запись уже существует, то прерываем операцию
        if booking_result:
            # await bot.send_message(user_id, 'К сожалению, место занято. Начните процедуру заново')
            for admin in await admins_id():
                await bot.send_message(
                    admin,
                    f"К сожалению, место на {booking_result.date} занято пользователем "
                    f"{booking_result.username} {booking_result.phone}. Создайте новое место и повторите запись",
                )
            await send_telegram(
                f"Пользователь {user_id} не смог записаться, так как место уже занято. Может его опередили"
            )
            return {"error": "На это время уже существует бронирование. Пожалуйста, выберите другое время."}
        info_reminder = scheduler.add_job(
            text_reminder,
            "date",
            run_date=date - timedelta(hours=1),
            args=(user_id, name_service, name, date, username, await get_location_db()),
        )
        goodbye_reminder = scheduler.add_job(
            text_goodbye, "date", run_date=date + timedelta(hours=2), args=(user_id, name_service, name, date, username)
        )
        add_user = Books(
            date=date,
            username=username,
            fullname=name,
            service_type=name_service,
            user_id=user_id,
            event_uid=event_uid_var,
            alarm_uid=alarm_uid_var,
            todo_uid=todo_uid_var,
            reminder_id=info_reminder.id,
            goodbye_id=goodbye_reminder.id,
        )
        # add_user = update(Books).where(Books.date == date).values(
        #     username=username,
        #     fullname=name,
        #     service_type=name_service,
        #     user_id=user_id,
        #     event_uid=event_uid_var,
        #     alarm_uid=alarm_uid_var,
        #     todo_uid=todo_uid_var
        # )

        # Обновляем количество бронирований
        qnt_books = await select_user(user_id)
        add_quantity = update(User).where(User.id == user_id).values(books=qnt_books.books + 1)

        # Выполняем запросы и коммитим изменения
        session.add(add_user)
        await session.execute(add_quantity)
        await session.commit()

        # Возвращаем информацию о бронировании
        user_props = await select_user(user_id)
        return {
            "date": date,
            "service_type": name_service,
            "add_event_name": user_props.name,
            "add_event_username": user_props.username,
            "event_uid_var": event_uid_var,
            "todo_uid_var": todo_uid_var,
            "second_alarm_uid": second_alarm_uid,
            "daily_reminder_alarm_uid": daily_reminder_alarm_uid,
        }


async def select_book_user(user_id):
    async with AsyncSession(engine) as session:
        stmt = select(Books).where(Books.user_id == user_id)
        result = await session.execute(stmt)
        book_user = result.scalars().all()
        return book_user


async def select_books():
    async with AsyncSession(engine) as session:
        stmt = select(Books)
        result = await session.execute(stmt)
        book_user = result.scalars().all()
        return book_user


async def get_name_service(date: datetime, user_id: int):
    async with AsyncSession(engine) as session:
        stmt = select(Books).where(and_(Books.user_id == user_id, Books.date == date))
        result = await session.execute(stmt)
        book_user = result.scalars().first()

        # Проверяем, найден ли book_user
        if book_user:
            return book_user.service_type
        else:
            return None


async def get_location_db() -> Props:
    async with AsyncSession(engine) as session:
        stmt = select(Props).where(Props.id == 0)
        result = await session.execute(stmt)
        return result.scalar_one_or_none()


async def get_location_name() -> Props:
    async with AsyncSession(engine) as session:
        stmt = select(Props).where(Props.id == 6)
        result = await session.execute(stmt)
        return result.scalar_one_or_none()


async def record_message_nameid(name, id) -> Messages:
    async with AsyncSession(engine) as session:
        stmt = Messages(name=name, message_id=id)
        session.add(stmt)
        await session.commit()


# async def add_blacklist(message):
#     async with AsyncSession(engine) as session:
#         add = awaiting_users()


async def add_to_blacklist(user_id):
    async with AsyncSession(engine) as session:
        target_user = update(User).where(User.id == int(user_id)).values(blacklist_status=True)
        await session.execute(target_user)
        await session.commit()
        return True


async def out_from_blacklist(user_id):
    async with AsyncSession(engine) as session:
        target_user = update(User).where(User.id == int(user_id)).values(blacklist_status=False)
        await session.execute(target_user)
        await session.commit()
        return True


async def change_proportion_status():
    async with AsyncSession(engine) as session:
        option = await select_option(6)
        if option.status is True:
            user = update(Options).where(Options.id == 6).values(status=False)
        elif option.status is False:
            user = update(Options).where(Options.id == 6).values(status=True)
        await session.execute(user)
        try:
            await session.commit()
            # user = await select_user(user_id)
            # logger.debug(f'user_autobook is {user.autobook}')
            return option.status
        except IntegrityError:
            logger.debug("Откат session.add")
            await session.rollback()  # откат
            return False


async def change_autobook_status(user_id):
    async with AsyncSession(engine) as session:
        user = await select_user(user_id)
        if user.autobook == True:
            user = update(User).where(User.id == user_id).values(autobook=False)
        elif user.autobook is False:
            user = update(User).where(User.id == user_id).values(autobook=True)
        await session.execute(user)
        try:
            await session.commit()
            user = await select_user(user_id)
            logger.debug(f"user_autobook is {user.autobook}")
            return True
        except IntegrityError:
            logger.debug("Откат session.add")
            await session.rollback()  # откат
            return False


async def data_base_month(date_str: str, user_init: int):
    """
    Добавление слотов для пользователей

    :param date_str: Строка в формате "%Y-%m-%d"
    :param user_init: id админа добавившего места
    """
    date = datetime.strptime(date_str, "%Y-%m-%d %H:%M")
    # but_props = await select_but(date_str)
    async with AsyncSession(engine) as session:
        """
        Как вариант сделать админу возможность создавать окна отдельно для каждого вида услуги
        """
        add_book_place = Books(date=date)
        # update_admin_time = update(Books).where(table.id == day).values(client_username=f'{but_props.client_username} ;',
        #                                                                 client_fullname=f'{but_props.client_fullname} ;',
        #                                                                 client_id=f'{but_props.client_id} ;',
        #                                                                 admin_time=f'{but_props.admin_time}{time};',
        #                                                                 service_type=f'{but_props.service_type} ;',
        #                                                                 events_uids=f'{but_props.events_uids} ;',
        #                                                                 todo_uids=f'{but_props.todo_uids} ;',
        #                                                                 alarms_uids=f'{but_props.alarms_uids} ;')
        session.add(add_book_place)
        try:
            await session.commit()
            logger.debug(f"Слот на {date_str} успешно добавлен")
            await send_telegram(f"Слот на {date_str} успешно добавлен by {user_init}")
        except Exception as e:
            logger.debug(f"Ошибка добавления слота {date_str} by {user_init} {e}")
            await send_telegram(f"Ошибка добавления слота {date_str} by {user_init} {e}")


async def reg_service_type(name_ser, price, proportion_req, proportion_status):
    qnt_servicetypes = await select_servicetypes()
    logger.debug(f"qnt_servicetypes {len(qnt_servicetypes)}")
    async with async_session() as session:
        name = ServiceType(
            name=name_ser, price=int(price), proportion=proportion_req, proportion_status=proportion_status
        )
        try:
            async with session.begin():
                session.add(name)
                await session.commit()
                return True
        except Exception as e:
            logger.info(f"При записи услуги в servicetype возникла ошибка {e}")
            await session.rollback()
            return False


# async def select_partners():
#     async with async_session() as session:
#         partners = await session.query(Partners).all()
#         return partners


async def get_params_partner_by_id(id) -> Partners:
    async with async_session() as session:
        partner = await session.get(Partners, id)
        return partner


async def record_partner_name(id):
    async with async_session() as session:
        partner = await session.query(Partners).filter(Partners.id == id).first()
        if partner is None:
            return False
        else:
            return partner


async def record_partner_user_table(user_id: int, partner_id: int):
    partner = await select_partner(partner_id)
    async with AsyncSession(engine) as session:
        get_name = update(User).where(User.id == user_id).values(partner=partner.partner)
        await session.execute(get_name)
        # partner_prop = await session.get(Partners, partner_id)
        put_digit_partners = (
            update(Partners).where(Partners.id == partner_id).values(quantity_users=partner.quantity_users + 1)
        )
        await session.execute(put_digit_partners)
        await session.commit()


async def register_client(message) -> User:
    async with async_session() as session:
        # user_check = await select_user(message.from_user.id)
        username = message.from_user.username if message.from_user.username else None
        user = User(
            id=int(message.from_user.id),
            username=str(username),
            name=str(message.from_user.full_name),
            register_date=f"{datetime.now().strftime('%d-%m-%Y %H:%M')}",
            last_activity=f"{datetime.now().strftime('%d-%m-%Y %H:%M')}",
            phone="",
            books=0,
            quantity_canceletion=0,
            transfer_qnt=0,
            blacklist_status=False,
            caldav_authorization=False,
        )
        try:
            async with session.begin():
                session.add(user)
                await session.commit()
                logger.info(f"Регистрация {message.from_user.id} {message.from_user.username} в БД прошла успешно")
                # ftp_add_user(message.from_user.id)
                # if user_check is None:
                #     logger.debug('Делаем календарь аккаунт для пользователя')
                #     await new_sftp_user(message.from_user.id)
                return True
        except IntegrityError:
            logger.info(f"Что-то пошло не так при регистрации от {message.from_user.username}")
            await session.rollback()  # откатываем session.add(user)
            return False


async def register_client_by_admin(user_id: int, username: str, name: str):
    async with async_session() as session:
        user_check = await select_user(user_id)
        # username = message.from_user.username if message.from_user.username else None
        user = User(
            id=user_id,
            username=str(username),
            name=name,
            register_date=f"{datetime.now().strftime('%d-%m-%Y %H:%M')}",
            last_activity=f"{datetime.now().strftime('%d-%m-%Y %H:%M')}",
            phone="",
            books=0,
            quantity_canceletion=0,
            transfer_qnt=0,
            blacklist_status=False,
            caldav_authorization=False,
        )
        try:
            async with session.begin():
                session.add(user)
                await session.commit()
                logger.info(f"Регистрация, инициируемая админом пользователя {user_id} {username} в БД прошла успешно")
                # ftp_add_user(message.from_user.id)
                if user_check is None:
                    logger.debug("Делаем календарь аккаунт для пользователя")
                    await new_sftp_user(user_id)
                return True
        except IntegrityError as e:
            logger.info(f"Что-то пошло не так при регистрации админом пользователя {user_id} {username} {e}")
            await session.rollback()  # откатываем session.add(user)
            return False


async def update_user(message):
    async with AsyncSession(engine) as session:
        # username = message.from_user.username if message.from_user.username else None
        user = (
            update(User)
            .where(User.id == message.from_user.id)
            .values(
                username=message.from_user.username,
                name=message.from_user.full_name,
                last_activity=f"{datetime.now().strftime('%d-%m-%Y %H:%M')}",
            )
        )
        await session.execute(user)
        await session.commit()


async def select_but(date: str) -> Books:
    date_obj = datetime.strptime(date, "%Y-%m-%d")
    async with AsyncSession(engine) as session:
        stmt = select(Books).where(func.date(Books.date) == date_obj.date())
        result = await session.execute(stmt)
        return result.mappings().all()


async def delete_book_id(message):  # удаляет записи о дате и времени из базы данных (нужно для автоматической рассылки)
    async with AsyncSession(engine) as session:
        date_delete = update(User).where(User.id == message.from_user.id).values(date="")
        await session.execute(date_delete)
        time_delete = update(User).where(User.id == message.from_user.id).values(time="")
        await session.execute(time_delete)
        try:
            await session.commit()
            logger.debug(f"{message.text} успешно добавлено в БД users")
        except Exception as e:
            logger.debug(f"Ошибка добавления {message.text} {e}")
            await session.rollback()


async def record_canceletion(message):
    async with AsyncSession(engine) as session:
        user_props = await select_user(message.from_user.id)
        rec_canc = (
            update(User)
            .where(User.id == message.from_user.id)
            .values(quantity_canceletion=user_props.quantity_canceletion + 1)
        )
        await session.execute(rec_canc)
        try:
            await session.commit()
        except Exception as e:
            logger.warning(f"Ошибка коммита record_canceletion {e}")
            await session.rollback()


async def record_caldav_auth_data(id_user):
    async with AsyncSession(engine) as session:
        rec_caldav_auth = update(User).where(User.id == id_user).values(caldav_authorization=True)
        await session.execute(rec_caldav_auth)
        try:
            await session.commit()
        except Exception as e:
            logger.warning(f"Ошибка коммита record_caldav_auth_data {e}")
            await session.rollback()


async def add_time_user(message):  # добавляет время в базу данных
    async with AsyncSession(engine) as session:
        time_update = update(User).where(User.id == message.from_user.id).values(date=f"{user.time} {message.text}")
        await session.execute(time_update)
        try:
            await session.commit()
            logger.debug(f"{message.text} успешно добавлено в БД users")
        except Exception as e:
            logger.debug(f"Ошибка добавления {message.text} {e}")
            await session.rollback()


async def add_date_user(message):  # добавляет дату в базу данных
    async with AsyncSession(engine) as session:
        date_update = update(User).where(User.id == message.from_user.id).values(date=f"{user.date} {message.text}")
        await session.execute(date_update)
        try:
            await session.commit()
            logger.debug(f"{message.text} успешно добавлено в БД users")
        except Exception as e:
            logger.debug(f"Ошибка добавления {message.text}")
            await session.rollback()


async def select_option(option: int) -> Options:
    async with AsyncSession(engine) as session:
        stmt = select(Options).where(Options.id == option)
        result = await session.execute(stmt)
        return result.scalar_one_or_none()


async def record_data_autobook(user_id: int, username: str, date: datetime, service: str):
    # from loader import storage
    # redis_prop = storage.redis
    # timestamp = str(datetime.now().timestamp()).split('.')[0]
    # cargo = {'user_id': user_id, 'username': username, 'date': date, 'service_type': service}
    # redis_prop.set(f'timestamp:{timestamp}', json.dumps(cargo))
    async with AsyncSession(engine) as session:
        async with session.begin():
            timestamp = int(str(datetime.now().timestamp()).split(".")[0])
            stmt = data_autobook(
                user_id=user_id, username=username, date=date, timestamp=timestamp, service_type=service
            )
            session.add(stmt)
            try:
                await session.commit()
                logger.debug("tip commit succes")
            except Exception as e:
                logger.debug(f"tip commit error {e}")
                await session.rollback()
            return timestamp
    # return timestamp


async def record_transfer_quantity(message):
    async with AsyncSession(engine) as session:
        user_props = await select_user(message.from_user.id)
        rec_canc = update(User).where(User.id == message.from_user.id).values(transfer_qnt=user_props.transfer_qnt + 1)
        await session.execute(rec_canc)
        try:
            await session.commit()
        except Exception as e:
            logger.warning(f"Ошибка коммита record_quantity {e}")
            await session.rollback()


async def record_user_id_message_id_to_autobook(timestamp, user_id, message_id):
    async with AsyncSession(engine) as session:
        user_select = await select_autobook_record(timestamp)
        if user_select.message_id_send is None:
            # logger.debug(f'data_autobook.user_id {data_autobook.user_id} data_autobook.user_id {data_autobook.message_id_send}')
            stmt = (
                update(data_autobook)
                .where(data_autobook.timestamp == int(timestamp))
                .values(user_id_send=f"{user_id}", message_id_send=f"{message_id}")
            )
        else:
            stmt = (
                update(data_autobook)
                .where(data_autobook.timestamp == int(timestamp))
                .values(
                    user_id_send=f"{user_select.user_id_send};{user_id}",
                    message_id_send=f"{user_select.message_id_send};{message_id}",
                )
            )
        await session.execute(stmt)
        await session.commit()


async def delete_data_autobook(timestamp):
    async with AsyncSession(engine) as session:
        # ses = await session.get(data_autobook, user_id)
        # await session.delete(user_id)
        logger.debug(f"user_id {timestamp}")
        stmt = delete(data_autobook).where(data_autobook.timestamp == int(timestamp))
        # stmt = data_autobook
        await session.execute(stmt)
        await session.commit()


async def select_date_for_clean_everyday_date(date: datetime):
    dates, service_types, users_id, usernames, fullnames, event_uid, alarm_uid, todo_uid = (
        [],
        [],
        [],
        [],
        [],
        [],
        [],
        [],
    )
    async with AsyncSession(engine) as session:
        stmt = select(Books).where(func.date(Books.date) == date.date()).order_by(Books.date.asc())
        result = await session.execute(stmt)
        result = result.scalars().all()

        for row in result:
            users_id.append(row.user_id)
            service_types.append(row.service_type)
            dates.append(row.date)
            usernames.append(row.username)
            fullnames.append(row.fullname)
            event_uid.append(row.event_uid)
            alarm_uid.append(row.alarm_uid)
            todo_uid.append(row.todo_uid)
    return users_id, service_types, dates, usernames, fullnames, event_uid, alarm_uid, todo_uid


async def clean_line_day_by_id_day(date: datetime):
    (
        users_id,
        service_types,
        dates,
        usernames,
        fullnames,
        event_uids,
        alarm_uid,
        todo_uids,
    ) = await select_date_for_clean_everyday_date(date)
    async with AsyncSession(engine) as session:
        for user_id, service_type, date_target, username, fullname, event_uid, todo_uid in zip(
            users_id, service_types, dates, usernames, fullnames, event_uids, todo_uids
        ):
            await add_line_day_in_archive(user_id, date_target, username, fullname, service_type)
            try:
                await delete_event_request(event_uid, todo_uid)
            except Exception as e:
                logger.info(f"Ошибка удаления события из календаря юзера {user_id} {e}")
            stmt = delete(Books).where(Books.date == date_target)
            await session.execute(stmt)
        await session.commit()
    return True


async def select_autobook_records():
    async with AsyncSession(engine) as session:
        query = select(data_autobook)
        result = await session.execute(query)
        datas = result.scalars().all()
        return datas


async def select_archive():
    async with AsyncSession(engine) as session:
        query = select(Archive)
        result = await session.execute(query)
        datas = result.scalars().all()
        return datas


async def select_autobook_record(timestamp) -> data_autobook:
    async with AsyncSession(engine) as session:
        stmt = select(data_autobook).where(data_autobook.timestamp == int(timestamp))
        result = await session.execute(stmt)
        return result.scalar_one_or_none()


async def select_options():
    async with AsyncSession(engine) as session:
        query = select(Options)
        result = await session.execute(query)
        ser_type = result.scalars().all()
        return ser_type


# async def change_single_service_proportion_status():
#     async with AsyncSession(engine) as session:
#         stmt = update(ServiceType).where(ServiceType.id == )


async def change_opt_status(option_id):
    async with AsyncSession(engine) as session:
        # stmt = update(Options).where(Options.id == option_id).values(status = False)
        prop = await session.get(Options, int(option_id))
        if prop.status is True:
            stmt = update(Options).where(Options.id == option_id).values(status=False)
        else:
            stmt = update(Options).where(Options.id == option_id).values(status=True)
        await session.execute(stmt)
        await session.commit()
        # async with session.begin():
        #     stmt = update(Options).where(Options.id == option_id).values(status=status)
        #     await session.execute(stmt)
        #     try:
        #         await session.commit()
        #         logger.debug('tip commit succes')
        #     except Exception as e:
        #         logger.debug(f'tip commit error {e}')
        #         await session.rollback()
        #     return True


# async def


async def select_user(user_id: int) -> User:
    async with AsyncSession(engine) as session:
        stmt = select(User).where(User.id == int(user_id))
        result = await session.execute(stmt)
        return result.scalar_one_or_none()


async def select_servicetypes():
    async with AsyncSession(engine) as session:
        query = select(ServiceType)
        result = await session.execute(query)
        ser_type = result.scalars().all()
        return ser_type


async def delete_service_by_id(id):
    async with AsyncSession(engine) as session:
        stmt = delete(ServiceType).where(ServiceType.id == int(id))
        await session.execute(stmt)
        await session.commit()
        return True


async def delete_date_book(date: datetime, user_id):
    async with AsyncSession(engine) as session:
        if user_id is None:
            stmt = delete(Books).where(Books.date == date)
            # del_event = select(Books).where(Books.date == date)
            # del_event
        else:
            stmt = delete(Books).where(and_(Books.date == date, Books.user_id == user_id))
            del_event = select(Books).where(and_(Books.date == date, Books.user_id == user_id))
            result_del_event = await session.execute(del_event)
            res = result_del_event.scalar_one_or_none()

        await session.execute(stmt)
        await session.commit()
        return True


async def set_block_status_user(user_id: int):
    async with AsyncSession(engine) as session:
        stmt = update(User).where(User.id == int(user_id)).values(blocked=True)
        await session.execute(stmt)
        await session.commit()
        return True


async def select_servicetype(name_service):
    async with AsyncSession(engine) as session:
        query = select(ServiceType).where(ServiceType.name == name_service)
        result = await session.execute(query)
        ser_type = result.scalar_one_or_none()
        return ser_type


async def year_res_reminder_users():
    async with AsyncSession(engine) as session:
        stmt = select(User).where(User.year_results == False)
        result = await session.execute(stmt)
        users = result.scalars().all()
        return users


# async def check_table_in_confirm(table, day):


async def create_tables_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def add_awaiting(message: aiogram.types.Message):
    """
    Добавление юзера в список ожидания

    :param message: aiogram.types.Message сообщение от пользователя
    """
    async with AsyncSession(engine) as session:
        delay_user = awaiting_users(
            id=int(message.from_user.id),
            username=str(message.from_user.username),
            name=str(message.from_user.full_name),
        )
        try:
            async with session.begin():
                session.add(delay_user)
                await session.commit()
                return True
        except IntegrityError:
            await session.rollback()  # откатываем session.add(user)
            return False
        # session.add(delay_user)
        # await session.commit()


async def select_users():
    async with AsyncSession(engine) as session:
        query = select(User)
        result = await session.execute(query)
        users = result.scalars().all()
        return users


async def select_blacklist():
    async with AsyncSession(engine) as session:
        query = select(User)
        result = await session.execute(query)
        users = result.scalars().all()
        return users


async def delete_users_from_awaiting(message):
    async with AsyncSession(engine) as session:
        # id = await session.get(awaiting_users, id)
        delete_user = delete(awaiting_users).where(awaiting_users.id == message.from_user.id)
        await session.execute(delete_user)
        await session.commit()


async def delete_messsage_autobook(id_dict):
    async with AsyncSession(engine) as session:
        add_button = update(Messages).where


async def select_user_group(user_id) -> User:
    async with AsyncSession(engine) as session:
        groupuser = select(User).where(User.group == user_id)
        return groupuser


async def delete_user(user_id):
    async with AsyncSession(engine) as session:
        try:
            delete_user = delete(User).where(User.id == user_id)
            await session.execute(delete_user)
        except Exception as e:
            raise e


async def delete_user_id_from_user_awaiting(user_id):
    async with AsyncSession(engine) as session:
        try:
            delete_user = delete(User).where(User.id == user_id)
            await session.execute(delete_user)
            # user = await session.get(awaiting_users, user_id)
            # await session.delete(user.id)
            # await session.commit()
        except Exception as e:
            # await session.rollback()
            raise e


async def create_test_base():
    async with AsyncSession(engine) as session:
        a, list_cargo = 0, []
        while a < 200:
            obj = User(id=a)
            list_cargo.append(obj)
            a += 1
        session.add_all(list_cargo)
        await session.commit()


async def update_location_details(location_details: str):
    async with AsyncSession(engine) as session:
        async with session.begin():
            stmt = update(Props).where(Props.id == 6).values(options=location_details)
            await session.execute(stmt)
            await session.commit()


async def update_master_location(location: str):
    async with AsyncSession(engine) as session:
        async with session.begin():
            stmt = update(Props).where(Props.id == 0).values(options=location)
            await session.execute(stmt)
            await session.commit()


async def update_change_greetings(greetings: str):
    async with AsyncSession(engine) as session:
        stmt = update(Props).where(Props.id == 7).values(options=greetings)
        await session.execute(stmt)
        await session.commit()


async def create_options_startup():
    async with AsyncSession(engine) as session:
        opt = Options(
            id=1, name="autobook", name_rus="🤖 Автозапись", status=False
        )  # статус вкл\выкл;время открытия;дата открытия
        opt1 = Options(id=2, name="stickers", name_rus="💬 Стикеры", status=True)
        # opt2 = Options(id=3, name='payment', name_rus='💳 Оплата', status=False)
        opt3 = Options(id=4, name="service", name_rus="🛎️ Услуги", status=False)
        opt4 = Options(id=5, name="booking_ban", name_rus="🔒📆 Блокировка след месяца", status=False)
        # opt5 = Options(id=6, name='proportion', name_rus='📐 Пропорции записи', status=True)
        # opt6 = Options(id=7, name='Anastasi AI', name_rus='Anastasi AI', status=True)
        opt7 = Options(id=8, name="booking_ban_now", name_rus="⏹️ Остановка записи", status=False)
        session.add_all([opt, opt1, opt3, opt4, opt7])
        try:
            await session.commit()
        except Exception as e:
            logger.debug(f"Исключение на этапе создания записей options {e}")


async def create_props_startup():
    async with AsyncSession(engine) as session:
        prop0 = Props(id=0, name="master_location", options="")
        prop1 = Props(id=2, name="Contact_master", options="")
        prop2 = Props(id=3, name="tariff", options="premium")
        prop3 = Props(id=4, name="name_master", options="")
        prop4 = Props(id=5, name="admins_id", options=os.getenv("ADMINS_ID", ""))
        master_location_details = Props(id=6, name="master_location_details", options="")
        start_command = Props(id=7, name="start_command", options="Добро пожаловать!")

        session.add_all([prop0, prop1, prop2, prop3, prop4, master_location_details, start_command])
        try:
            await session.commit()
        except Exception as e:
            logger.debug(e)


async def set_reminders_and_goodbye():
    """Восстановить напоминания/прощания для будущих записей после рестарта бота."""
    now = datetime.now()
    async with AsyncSession(engine) as session:
        books = await select_books()
        location = await get_location_db()
        for book in books:
            # пропускаем свободные слоты (user_id IS NULL) и прошедшие записи
            if book.user_id is None or book.date is None or book.date <= now:
                continue
            date_reminder = book.date - timedelta(hours=1)
            date_goodbye = book.date + timedelta(hours=2)
            if date_reminder > now:
                scheduler.add_job(
                    text_reminder,
                    "date",
                    run_date=date_reminder,
                    args=(book.user_id, book.service_type, book.fullname, book.date, book.username, location),
                    id=book.reminder_id or None,
                    replace_existing=True,
                )
            scheduler.add_job(
                text_goodbye,
                "date",
                run_date=date_goodbye,
                args=(book.user_id, book.service_type, book.fullname, book.date, book.username),
                id=book.goodbye_id or None,
                replace_existing=True,
            )
            logger.info(f"Восстановлены задачи для записи {book.date}")
        await session.commit()


async def create_partners_types():
    async with AsyncSession(engine) as session:
        partner_type = Partners(partner=os.getenv("MASTER_SITE", "example.com"), quantity_users=0)
        session.add(partner_type)
        # session.add_all([partner_type, partner_type1])
        try:
            await session.commit()
        except Exception as e:
            logger.debug(f"Исключение на этапе создания записей options {e}")


async def record_to_autoopen(cargo):
    async with AsyncSession(engine) as session:
        prop = update(Props).where(Props.id == 1).values(options=cargo)
        await session.execute(prop)
        await session.commit()


async def select_prop(id):
    async with AsyncSession(engine) as session:
        prop = select(Props).where(Props.id == id)
        result = await session.execute(prop)
        return result.scalar_one_or_none()


async def update_start_command(text: str):
    """Сохранить приветствие (стартовое сообщение) в Props id=7"""
    async with AsyncSession(engine) as session:
        stmt = update(Props).where(Props.id == 7).values(options=text)
        await session.execute(stmt)
        await session.commit()


async def delete_image_by_id(image_id: int) -> bool:
    """Удалить фото (прайс/портфолио) из БД по первичному ключу"""
    async with AsyncSession(engine) as session:
        stmt = delete(Images).where(Images.id == image_id)
        result = await session.execute(stmt)
        await session.commit()
        return result.rowcount > 0


async def set_block_user(user_id):
    async with AsyncSession(engine) as session:
        prop = update(User).where(User.id == user_id).values(blocked=True)
        await session.execute(prop)
        await session.commit()


async def select_partner(id) -> Partners:
    async with AsyncSession(engine) as session:
        partner = select(Partners).where(Partners.id == id)
        result = await session.execute(partner)
        return result.scalar_one_or_none()


async def set_option_status(opt_name, status):
    async with AsyncSession(engine) as session:
        prop = await select_option(opt_name)
        if prop.status == True:
            return "Already True"
        # else:


async def get_quantity_rows_users(user_id):
    async with engine.begin() as session:
        # query = select(count() + 1).select_from(User).where(User.id < user_id)
        # query = select(func. + 1).select_from(User).where(User.id < user_id)
        position_query = (
            select(func.row_number()).select_from(User).order_by(User.id).where(User.id == user_id).as_scalar()
        )
        # result = await async_session.execute(query
        position = await session.scalar(position_query)
        # count = result.scalar()
        return position


async def parsing_users_id():
    users = await select_users()
    for user in users:
        with open("id_users.txt", "a+", encoding="utf8") as f:
            f.write(f"{user.id}")


async def get_users_ordered_by_books():
    async with AsyncSession(engine) as session:
        query = select(User).order_by(User.books.asc())
        result = await session.execute(query)
        users = result.scalars().all()
    return users


async def get_users_ordered_by_canceled():
    async with AsyncSession(engine) as session:
        query = select(User).order_by(User.quantity_canceletion.asc())
        result = await session.execute(query)
        users = result.scalars().all()
    return users


# async def get_user_by_date(date: datetime):
#     async with AsyncSession(engine) as session:
#         stmt = select(Books).where(Books.date == date)


async def get_user_position_by_id(user_id: int):
    top_books, top_canceled = [], []
    users_books = await get_users_ordered_by_books()
    users_canceled = await get_users_ordered_by_canceled()

    # Ищем индекс пользователя с нужным `id`
    for position, user in enumerate(users_books, start=1):
        if user.id == user_id:
            top_books.append(position)
            # return position  # Возвращаем позицию (начинаем с 1)

    for position, user in enumerate(users_canceled, start=1):
        if user.id == user_id:
            top_canceled.append(position)
            # return position  # Возвращаем позицию (начинаем с 1)

    return top_books, top_canceled


async def qnt_visits_users():
    users = await select_users()
    for user in users:
        user_id = user.id
        visits = user.books
        canceled = user.quantity_canceletion
        top_books, top_canceled = await get_user_position_by_id(user_id)
        logger.debug(f"Пользователь {user.id} посетил {visits} раз")
        text = (
            f"количество бронирований: {visits}\n"
            f"количество отмен записей: {canceled}\n"
            f"место по бронированиям среди юзеров: {top_books}\n"
            f"место по отменам среди юзеров: {top_canceled}"
        )


async def sum_canceletion():
    canceled = 0
    users = await select_users()
    for user in users:
        canceled = canceled + user.quantity_canceletion
    return canceled


async def sum_books():
    books = 0
    users = await select_users()
    for user in users:
        books = books + user.books
    return books


async def get_first_visit(user_id: int):
    async with AsyncSession(engine) as session:
        stmt = select(Archive).where(Archive.user_id == user_id)
        result = await session.execute(stmt)
        first_visit = result.scalars().first()
        if first_visit is None:
            return None
        # time_prop = datetime.strptime(f'{first_visit.time}0', '%d.%m.%Y %H:%M')
        month_name = await translate_month(first_visit.time.strftime("%B"))
        weekday = await weekday_translate(first_visit.time.strftime("%A"))
        time_prop_dict = {
            "month": month_name,
            "day": first_visit.time.day,
            "weekday": weekday,
            "time": first_visit.time.strftime("%H:%M"),
        }
        return time_prop_dict


# async def avg_not_visits_qnt_target(user_id: int):


async def avg_not_visits_qnt_total(user_id: int):
    """
    Количество непосещений среднее по клиентам в общем в процентах
    """
    top_number, cancel_report, cancel_qnt = 0, None, 0
    total_not_visits = []
    async with AsyncSession(engine) as session:
        stmt = select(User).filter(User.books > 0).order_by(desc(User.quantity_canceletion))
        result = await session.execute(stmt)
        users = result.scalars().all()

        for user in users:
            if user.id != MASTER_ID:
                top_number += 1
                if user.id == user_id:
                    break

        for user in users:
            if user.id != MASTER_ID:
                cancle_user = user.quantity_canceletion

                total_not_visits.append(cancle_user)

        avg_total_not_visits = sum(total_not_visits) / int(len(total_not_visits)) if total_not_visits else 0
        logger.debug(f"avg_total_not_visits {int(avg_total_not_visits)}")

        for user in users:
            if user.id == user_id:
                cnc_user = round(user.quantity_canceletion / avg_total_not_visits) if avg_total_not_visits else 0
                logger.debug(f"cnc_user {cnc_user} {user.username}")
                if cnc_user > 0 and cnc_user != round(avg_total_not_visits):
                    # logger.debug(f'Вы отменяли записи в среднем на {int(cnc_user)}% чаще других клиентов{user.username}')
                    # logger.debug(f'Вы отменяли записи в среднем в {round(cnc_user)} раз чаще других клиентов')
                    cancel_qnt = user.quantity_canceletion
                    cancel_report = f"Ты отменяла записи в среднем в {round(cnc_user)} раз чаще других клиентов"
                elif cnc_user > 0 and cnc_user == round(avg_total_not_visits):
                    # logger.debug(f'Вы отменяли запись в среднем столько же сколько и другие клиенты')
                    cancel_qnt = user.quantity_canceletion
                    cancel_report = "Ты отменяла запись в среднем столько же сколько и другие клиенты"
                    # logger.debug(f'Ты отменяли записи в среднем в {cnc_user}% реже других клиентов{user.username}')
                else:
                    if user.quantity_canceletion < 2:
                        # logger.debug(f'Ты невероятно пунктуальна! За весь {datetime.now().year} год ты ни разу не отменила запись.')
                        cancel_qnt = 0
                        cancel_report = f"Ты невероятно пунктуальна! За весь {datetime.now().year} год ты ни разу не отменила запись."
                    else:
                        cancel_qnt = user.quantity_canceletion
                        cancel_report = f"Молодец! Ты отменяла запись в {round(cnc_user)} раза реже других клиентов"

        if top_number <= 3:
            top_number = 3
        elif 3 < top_number <= 5:
            top_number = 5
        elif 5 < top_number <= 10:
            top_number = 10
        elif 10 < top_number <= 15:
            top_number = 15
        elif 15 < top_number <= 20:
            top_number = 20
        else:
            top_number = 0

        return cancel_qnt, cancel_report, top_number


async def avg_visits_qnt_total(user_id: int):
    """
    Количество посещений среднее по клиентам в общем в процентах
    """

    books_qnt = await sum_books()

    visit_report = None
    visit_qnt = 0
    avg_books_qnt, avg_cancel_for_one_user_total, top_number = [], [], 0

    total_not_visits = []
    async with AsyncSession(engine) as session:
        stmt = select(User).filter(User.books > 0).order_by(desc(User.books))
        result = await session.execute(stmt)
        users = result.scalars().all()

        for user in users:
            if user.id != MASTER_ID:
                top_number += 1
                if user.id == user_id:
                    break

        for user in users:
            not_visits = 0
            if user.id != MASTER_ID:
                # top_position += 1

                books_user, cancle_user = user.books, user.quantity_canceletion
                true_visits = books_user - cancle_user
                avg_books_qnt.append(true_visits)

        avg_books_qnt_1 = sum(avg_books_qnt) / int(len(avg_books_qnt)) if avg_books_qnt else 0
        # avg_cancel_for_one_user = 0
        for user in users:
            not_visits = 0
            # if user.id != MASTER_ID and user.id == user_id:
            if user.id != MASTER_ID and user_id == user.id:
                # top_position += 1

                books_user, cancle_user = user.books, user.quantity_canceletion
                true_visits = books_user - cancle_user
                avg_cancel_for_one_user = ((true_visits / avg_books_qnt_1) * 100) - 100 if avg_books_qnt_1 else 0
                avg_cancel_for_one_user_total.append(avg_cancel_for_one_user)
                if int(avg_cancel_for_one_user) > 0:
                    # logger.debug(f'ты ходила на ногти на {int(avg_cancel_for_one_user)}% чаще чем средний клиент. '
                    #       f'Спасибо за твое доверие и регулярные визиты!')
                    visit_qnt = true_visits
                    visit_report = (
                        f"Ты навещала мастера на {int(avg_cancel_for_one_user)}% чаще других клиентов. Это впечатляет!"
                    )
                elif int(avg_cancel_for_one_user) == 0:
                    visit_qnt = true_visits
                    visit_report = (
                        "В этом году ты посещала мастера примерно так же, как и большинство клиентов. "
                        "Рады видеть, что ты находишь время для себя!"
                    )
                else:
                    visit_qnt = true_visits
                    visit_report = (
                        f"В этом году ты посещала мастера на {abs(int(avg_cancel_for_one_user))}% реже остальных клиентов. "
                        f"Мы всегда вам рады!"
                    )
                    logger.debug(visit_report)

    if top_number <= 3:
        top_number = 3
    elif 3 < top_number <= 5:
        top_number = 5
    elif 5 < top_number <= 10:
        top_number = 10
    elif 10 < top_number <= 15:
        top_number = 15
    elif 15 < top_number <= 20:
        top_number = 20
    else:
        top_number = 0

    logger.debug(f"VISIT REPORTS {visit_report}")
    return visit_qnt, visit_report, top_number


async def get_statistics(user_id: int):
    true_visits, total_not_visits = 0, []
    # books_qnt, cancel_qnt = await sum_books(), await sum_canceletion()
    async with AsyncSession(engine) as session:
        stmt = select(User).filter(User.books > 0).order_by(desc(User.books)).limit(10)

        # Выполняем запрос с использованием execute()
        result = await session.execute(stmt)
        users = result.scalars().all()

        top_position = 0

        for user in users:
            not_visits = 0
            if user.id != MASTER_ID:
                top_position += 1

                books_user, cancle_user = user.books, user.quantity_canceletion
                true_visits = books_user - cancle_user
                try:
                    not_visits = int(not_visits + (cancle_user / true_visits) * 100)
                except Exception as e:
                    logger.debug(f"Ошибка {e}")

                logger.debug(f"процент непосещений {not_visits}% top_position = {top_position}")
                total_not_visits.append(not_visits)

                logger.debug(user.id, user.quantity_canceletion, user.name, user.books)
        logger.debug(
            f"Количество непосещений среднее по клиентам в общем: {sum(total_not_visits) / int(len(total_not_visits))}"
        )

        logger.debug("Количество посещений среднее по клиентам в общем: ")


async def set_true_year_results(user_id: int):
    async with AsyncSession(engine) as session:
        stmt = update(User).where(User.id == user_id).values(year_results=True)
        await session.execute(stmt)
        await session.commit()


# asyncio.run(get_statistics(MASTER_ID))
# asyncio.run(avg_visits_qnt_total())
# asyncio.run(avg_not_visits_qnt_total())
# asyncio.run(get_first_visit(MASTER_ID))
# asyncio.run(avg_visits_qnt_total(MASTER_ID))
# asyncio.run(select_dates())
