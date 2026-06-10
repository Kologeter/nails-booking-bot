import asyncio, os, ftplib
import base64

from loader import logger
import random, datetime
from pathlib import Path
import xml.etree.ElementTree as ET
import httpx
# from fastapi import HTTPException

from vobject import vCard
from geopy import Nominatim
from icalendar import Calendar, Event, Alarm, vText, Todo, Journal
from data.config import admins_id, ENABLE_CALDAV
from concurrent.futures import ThreadPoolExecutor

import pysftp
# import aioftp
from aiogram.client.session import aiohttp
# from vobject import iCalendar
from datetime import datetime, timedelta
import requests, caldav, bcrypt
from aiocaldav import Calendar
from aiocaldav.davclient import DAVClient

from handlers.monts_dicts import month_rus_to_eng_digit

import ssl

from get_path import get_path_to_ics_files

# from utils.db_api.db_quick_commands import get_location_db

# from handlers.schedulers.tech_func import get_address_by_location
# from utils.db_api.db_quick_commands import get_location_db

# from utils.db_api.db_quick_commands import *

schema = os.getenv('SCHEMA')

caldav_url = os.getenv('CALDAV_URL', 'https://calendar.example.com/')

# headers = {"X-MY-CUSTOMER-HEADER": "123"}
'''
SOURCE

https://github.com/python-caldav/caldav/blob/master/examples/basic_usage_examples.py?ysclid=lr68auamow236174303


https://python.hotexamples.com/examples/vobject/-/iCalendar/python-icalendar-function-examples.html

#TODO
настроить ftp https://ruvds.com/ru/helpcenter/kak-nastroit-ftp-na-ubuntu-20-04-lts/

'''


async def create_vobject():
    vob = vCard()
    vob.add('FN').value = f"{os.getenv('MASTER_NAME', 'Мастер')}. Мастер по маникюру."
    vob.add('phone').value = os.getenv('MASTER_PHONE', '')
    vob.add('Instagram').value = os.getenv('MASTER_INSTAGRAM', '')
    vob.add('Telegram').value = os.getenv('MASTER_TELEGRAM', '')
    vob.add('Link').value = os.getenv('MASTER_SITE', '')
    return vob

async def get_text_location():
    longitude = os.getenv('LOCATION').split(',')[0]
    latitude = os.getenv('LOCATION').split(',')[1]
    # Создаем объект геокодера
    geolocator = Nominatim(user_agent="geoapi")

    # Получаем адрес по координатам
    location = geolocator.reverse((longitude, latitude), language="ru")

    # Вывод адреса
    if location:
        print(f"Адрес: {location.address}")
    else:
        print("Адрес не найден.")
    return location.address

async def new_sftp_user(id_user):
    if not ENABLE_CALDAV:
        return
    loop = asyncio.get_running_loop()
    password_uncrypted = await loop.run_in_executor(None, ftp_add_user, id_user)
    # password_uncrypted = ftp_add_user(id_user)
    logger.debug(f'id_user {id_user}\npassword {str(password_uncrypted).rstrip()}')
    admin_req = DAVClient(caldav_url, username=str(id_user), password=str(password_uncrypted).rstrip())
    principal = await admin_req.principal()
    await principal.make_calendar('anastasi_nails')
    # cal_props = await principal.calendar()
    logger.info(f'Успешно создана учетная запись в CALDAV для юзера id {id_user}')

def ftp_add_user(id_user):
    # cnopts = pysftp.CnOpts('~/.ssh/known_hosts')
    cnopts = pysftp.CnOpts()
    cnopts.hostkeys = None
    # Локальные файлы со списком пользователей создаются при первом запуске,
    # чтобы open(..., 'r+') не падал с FileNotFoundError на свежем деплое
    for _fname in ('users', 'users_uncrypted'):
        if not os.path.exists(_fname):
            open(_fname, 'a').close()
    additional_sec = random.randint(0000, 9999)
    password_uncrypted = f'{id_user}_{additional_sec}'
    salt = bcrypt.gensalt(10)
    encoded = bcrypt.hashpw(password_uncrypted.encode('utf8'), salt)
    password = encoded.decode('utf8')
    with pysftp.Connection(
        host=os.getenv('HOST_SERVER'),
        username=os.getenv('USERNAME_SERVER'),
        password=os.getenv('PASSWORD_SERVER'),
        cnopts=cnopts) as sftp:
        logger.debug("Connection succesfully established ... ")
        # return
        with open('users', 'r+', encoding='utf8') as file:
            lines = file.readlines()
            for line in lines:
                logger.debug(f'line {str(line.split(":")[0])} str(id_user) {id_user}')
                if str(line.split(':')[0]) == str(id_user):
                    logger.debug('return in "users"')
                    return
            logger.debug('Сейчас буду записывать пользователяяяяяяя')
            file.write(f'{id_user}:{password}\n')
        sftp.put("users", '/root/radicale/data/users')
        with open('users_uncrypted', 'r+', encoding='utf8') as file:
            lines = file.readlines()
            for line in lines:
                logger.debug(f'SECOND. line {str(line.split(":")[0])} str(id_user) {id_user}')
                if line.split(':')[0] == str(id_user):
                    logger.debug('return in "00users_uncr"')
                    return
            logger.debug('И тут тожееееееее')
            file.write(f'{id_user}:{password_uncrypted}\n')
        sftp.put("users_uncrypted", '/root/docker/radicale/data/users_uncrypted')
        # sftp.put("users", '/root/docker/radicale/data/users')
        logger.info('Файл users успешно загружен на SFTP-сервер')
    return password_uncrypted


async def bcrypt_hash_password():
    string = os.getenv('CALDAV_ADMIN_PASSWORD', '')
    salt = bcrypt.gensalt(10)
    encoded = bcrypt.hashpw(string.encode('utf8'), salt)
    logger.debug(encoded.decode('utf8'))



async def users_add():
    with open('users.txt', 'r', encoding='utf8') as users:
        users = users.readlines()
        users = [id.strip() for id in users]
        for user in users:
            additional_sec = random.randint(1000, 9999)
            password_uncrypted = f'{user}_{additional_sec}'
            salt = bcrypt.gensalt(10)
            encoded = bcrypt.hashpw(password_uncrypted.encode('utf8'), salt)
            password = encoded.decode('utf8')
            with open('users', 'a+', encoding='utf8') as file:
                file.write(f'{user}:{password}\n')
            with open('users_uncrypted', 'a+', encoding='utf') as file:
                file.write(f'{user}:{password_uncrypted}\n')


async def add_event(user_id, date: datetime, service, name, username_user, uid_event, uid_todo, uid_alarm_todo,
                    daily_reminder_alarm_uid):
    """
        Асинхронная функция для добавления события и задачи в календарь с напоминаниями.

        :param user_id: Идентификатор пользователя.
        :param date: datetime .
        :param service: Название услуги, связанной с событием.
        :param name: Полное имя пользователя, связанного с событием.
        :param username_user: Имя пользователя (username), для добавления в описание события.
        :param uid_event: Уникальный идентификатор события (UID).
        :param uid_todo: Уникальный идентификатор задачи (UID).
        :param uid_alarm_todo: Уникальный идентификатор первого напоминания.
        :param uid_second_alarm: Уникальный идентификатор второго напоминания.
        :param daily_reminder_alarm_uid: Уникальный идентификатор ежедневного напоминания.

        :return: Кортеж из двух строк:
            - event_ico: Имя файла .ics с событием.
            - todo_ico: Имя файла .ics с задачей.

        Функция выполняет следующие шаги:

        1. Проверяет наличие и валидность времени события. В случае ошибки выводит сообщение в лог и завершает работу.
        2. Загружает данные пользователей из локального файла `users_uncrypted`. Сравнивает идентификаторы пользователей с переданным `user_id` и списком администраторов `admins_id`.
        3. Создает уникальные объекты календаря (`Calendar`), события (`Event`), задачи (`Todo`), и добавляет соответствующие напоминания (`Alarm`).
        4. Сохраняет события и задачи в виде файлов `.ics`.
        5. Добавляет события и задачи в удаленный календарь через CalDAV, выполняя блокирующие вызовы в отдельном потоке с помощью `ThreadPoolExecutor`.
        6. Логирует успешное добавление событий и задач в календарь.

        Особенности:
        - Для каждого события создаются два напоминания: одно за час до события, другое — за день до события.
        - Файлы `.ics` сохраняются в локальную папку `ico_files` с именами, генерируемыми на основе ID пользователя и времени события.

        Исключения:
        - Ошибка при чтении файла пользователей или отсутствии необходимого времени приведет к завершению функции с логированием ошибки.
        - Функция требует наличия доступного CalDAV-сервера для добавления событий и задач.

        Пример использования:
        ```python
        await add_event(user_id=123, date=datetime(2024, 9, 25, 15, 30), service='Haircut', name='John Doe',
                        username_user='johndoe', uid_event='12345', uid_todo='54321', uid_alarm_todo='11111',
                        uid_second_alarm='22222', daily_reminder_alarm_uid='33333')
        ```

        """
    if not ENABLE_CALDAV:
        return None, None
    usernames, passwords = [], []


    # Чтение данных пользователей
    with open('users_uncrypted', 'r', encoding='utf8') as f:
        lines = f.readlines()
        users_admin = await admins_id()
        for line in lines:
            user_info = line.strip().split(':')
            user_id_from_file = int(user_info[0])
            # if user_id_from_file in admins_id or user_id_from_file == int(user_id): запись для клиентов тоже
            for admin in users_admin:
                if admin == user_id_from_file:
                    usernames.append(user_info[0])
                    passwords.append(user_info[1])
                # logger.debug(f'user_id {user_id_from_file} found')
                # usernames.append(user_info[0])
                # passwords.append(user_info[1])
    from icalendar import Calendar
    usernames, passwords = list(set(usernames)), list(set(passwords))
    logger.debug(f'usernames {usernames}\npasswords {passwords}')
    date_ready = date
    logger.debug('date for caldav %s' % date_ready)
    cal_to_user, todo_ico = await ics_file_for_user(user_id, name, date, service, uid_event, uid_todo, uid_alarm_todo, daily_reminder_alarm_uid)
    # Асинхронное выполнение блокирующих операций
    for user, password in zip(usernames, passwords):
        logger.debug("User: %s, Password: %s" % (user, password))
        flag = False
        cal, cal1 = Calendar(), Calendar()

        cal.add('prodid', '-//PYVOBJECT//NONSGML Version 1//EN')
        cal.add('version', '2.0')
        cal.add('X-WR-CALNAME', 'VALUE=TEXT:anastasi_nails')
        cal.add('method', "REQUEST")
        cal1.add('prodid', '-//PYVOBJECT//NONSGML Version 1//EN')
        cal1.add('version', '2.0')
        cal1.add('X-WR-CALNAME', 'VALUE=TEXT:anastasi_nails')
        cal1.add('method', "REQUEST")

        # Добавление события
        event = Event()
        event.add('DTSTART', date_ready)
        event.add('DTEND', date_ready + timedelta(hours=2))
        event.add('UID', uid_event)
        for admin in await admins_id():
            if admin == int(user):
                # event.add('ORGANIZER', f'MAILTO:{username_user}@{domain}')
                event.add('SUMMARY', f'{name} @{username_user} {service}' if int(user) in users_admin else service)
                flag = True
        if flag is False:
            event.add('SUMMARY', service)
        # event.add('SUMMARY', f'{name} @{username_user} {service}' if int(user) in admins_id else service)
        # event.add('LOCATION', vText("улица Баранова, с11\nМонино, Московская Область, Россия, 141170"))
        event.add('LOCATION', vText(f"{await get_text_location()}"))

        # Создание напоминаний
        alarm = Alarm()
        alarm.add("action", "DISPLAY")
        alarm.add('description', service)
        alarm.add("trigger", timedelta(hours=-1))
        alarm.add('UID', uid_alarm_todo)

        # Добавление второго напоминания
        second_alarm = Alarm()
        second_alarm.add("action", "DISPLAY")
        second_alarm.add('description', service)
        second_alarm.add("trigger", timedelta(days=-1))
        second_alarm.add('UID', daily_reminder_alarm_uid)

        # Добавление компонентов в календари
        event.add_component(alarm)
        event.add_component(second_alarm)
        cal.add_component(event)

        # Создание задачи
        todo = Todo()
        todo.add('dtstamp', datetime.now())
        todo.add('UID', uid_todo)
        todo.add('summary', service)
        todo.add('dtstart', date_ready)
        todo.add('due', date_ready + timedelta(hours=2))
        todo.add_component(alarm)
        cal1.add_component(todo)

        if flag is False:
            event_ico = f'event_{user_id}_{date_ready.strftime("%d.%m_%Hh")}.ics'
        else:
            event_ico = f'admin_event_{user_id}_{date_ready.strftime("%d.%m_%Hh")}.ics'
        # event_ico = f'event_{user_id}_{date_ready.strftime("%d.%m_%H")}.ics'
        todo_ico = f'todo_{user_id}_{date_ready.strftime("%d.%m_%Hh")}.ics'

        path = await get_path_to_ics_files()

        # Сохранение файлов
        with open(Path(path, event_ico), 'wb') as f:
            f.write(cal.to_ical())
        with open(Path(path, todo_ico), 'wb') as f:
            f.write(cal1.to_ical())

        admin_req = DAVClient(caldav_url, username=user, password=str(password).rstrip())

        # logger.debug(admin_req)
        principal = await admin_req.principal()
        choose_calendar = await principal.calendars()
        calend = choose_calendar[0]
        # logger.debug(f'calend.name {calend.name}')
        # calend.d
        if calend.name == os.getenv('SCHEMA'):
            await calend.add_event(cal.to_ical().decode())
            # logger.debug(cal1.to_ical().decode())
            await calend.add_todo(cal1.to_ical().decode())


        # await add_event_request(cal.to_ical().decode())
        # await add_event_request(cal1.to_ical().decode())
        logger.info(f'Событие на {date} {service} добавлено в календарь {user}')

        # Асинхронный вызов блокирующего кода через ThreadPoolExecutor
        # loop = asyncio.get_event_loop()
        # with ThreadPoolExecutor() as pool:
        #     calend = await loop.run_in_executor(pool, dav_client_blocking_call, caldav_url, user, password)

        # Добавление события и задачи в календарь
        # logger.debug(f'calend name {calend.name}')
        # if calend.name == 'anastasi_nails':
        #     calend.add_event(cal.to_ical().decode())
        #     calend.add_todo(cal1.to_ical().decode())
        #     logger.info(f'Событие на {date} {service} добавлено в календарь {user}')
    # cal_to_user = f'event_{user_id}_{date_ready.strftime("%d.%m_%H")}.ics'
    return cal_to_user, todo_ico
    # if flag is False:
    #     return event_ico, todo_ico
    # else:
    #     return event_ico, todo_ico

async def create_calendar(id_user, password_uncrypted):
    admin_req = DAVClient(caldav_url, username=str(id_user), password=str(password_uncrypted).rstrip())
    principal = await admin_req.principal()
    await principal.make_calendar('anastasi_nails')
    cal_props = await principal.calendar()
    # cal_props.set_properties()
    logger.info(f'Успешно создана учетная запись в CALDAV для юзера id {id_user}')

# async def delete_event(message, month, day, time):
def dav_client_blocking_call_for_delete(caldav_url, username, password, uid, todo_uid):
    from caldav import DAVClient

    client = DAVClient(caldav_url, username=username, password=password.rstrip())
    principal = client.principal()
    calendars = principal.calendars()

    # Операции удаления события и задачи
    for calendar in calendars:
        if calendar.name == os.getenv('SCHEMA'):
            try:
                delete_todo = calendar.todo_by_uid(str(todo_uid))
                delete_todo.delete()
            except Exception as e:
                logger.error(f'Ошибка удаления задачи: {e}')

            try:
                event_req = calendar.event_by_uid(str(uid))
                event_req.delete()
            except Exception as e:
                logger.error(f'Ошибка удаления события: {e}')
            break


async def delete_event(uid, todo_uid, user_id):
    usernames, passwords = [], []

    # Чтение данных пользователей
    with open('users_uncrypted', 'r', encoding='utf8') as f:
        lines = f.readlines()
        users_admin = await admins_id()
        for line in lines:
            user_info = line.strip().split(':')
            user_id_from_file = int(user_info[0])
            # if user_id_from_file in admins_id or user_id_from_file == int(user_id): запись для клиентов тоже
            for admin in users_admin:
                if admin == user_id_from_file:
                    usernames.append(user_info[0])
                    passwords.append(user_info[1])

    usernames, passwords = list(set(usernames)), list(set(passwords))  # Убираем дубликаты
    for username, password in zip(usernames, passwords):
        calend_id = await get_calendar_id(username, password)
        # await delete_event_request(calend_id, uid, username, password)
        # await delete_event_request(calend_id, todo_uid, username, password)
        await delete_event_request(calend_id, uid)
        await delete_event_request(calend_id, todo_uid)




    # Асинхронное выполнение блокирующих операций
    # loop = asyncio.get_event_loop()
    # with ThreadPoolExecutor() as pool:
    #     tasks = []
    #     for username, password in zip(usernames, passwords):
    #         # Создаем задачу для выполнения удаления в фоновом потоке
    #         tasks.append(loop.run_in_executor(
    #             pool, dav_client_blocking_call_for_delete, caldav_url, username, password, uid, todo_uid
    #         ))
    #
    #     # Ждем завершения всех задач
    #     await asyncio.gather(*tasks)


def dav_client_blocking_call_for_add_todo(caldav_url, username, password, cal_data):
    from caldav import DAVClient

    client = DAVClient(caldav_url, username=username, password=password.rstrip())
    principal = client.principal()
    calendars = principal.calendars()

    # Добавление задачи в календарь
    for calendar in calendars:
        if calendar.name == 'testing_calendar':
            calendar.add_event(cal_data)
            return True
    return False


async def add_todo(message, month, day, time):
    cal, alarm, todo = Calendar(), Alarm(), Todo()
    timestamp = datetime.now().timestamp()

    # Настройка календаря и задачи
    cal.add('prodid', '-//PYVOBJECT//NONSGML Version 1//EN')
    cal.add('version', '2.0')
    cal.add('X-WR-CALNAME', 'VALUE=TEXT:testing_calendar')
    cal.add('method', "REQUEST")

    # Настройка задачи
    todo.add('dtstamp', datetime.now())
    todo.add('summary', message)
    todo.add('status', 'NEEDS-ACTION')
    todo.add('dtstart', datetime(2024, month, day, time.hour, time.minute, 0))
    todo.add('due',
             datetime(2024, month, day, time.hour + 2, time.minute, 0))  # Предполагается, что задача длится 2 часа

    # Настройка напоминания
    alarm.add('action', 'display')
    alarm.add('description', 'Reminder')
    alarm.add('trigger', datetime(2024, month, day, time.hour - 5, time.minute, 0))  # Напоминание за 5 часов до события
    alarm.add('UID', timestamp)
    alarm.add('X-WR-ALARMUID', timestamp)
    todo.add_component(alarm)

    # Добавление задачи в календарь
    cal.add_component(todo)

    # Асинхронное выполнение блокирующего кода через ThreadPoolExecutor
    loop = asyncio.get_event_loop()
    with ThreadPoolExecutor() as pool:
        # Запуск блокирующей операции в отдельном потоке
        success = await loop.run_in_executor(pool, dav_client_blocking_call_for_add_todo, caldav_url, username,
                                             password, cal.to_ical().decode())

    if success:
        logger.debug('Задача успешно добавлена в календарь!')
    else:
        logger.debug('Ошибка при добавлении задачи в календарь.')

def dav_client_blocking_call_for_delete_todo(caldav_url, username, password, todo_uid):
    from caldav import DAVClient

    client = DAVClient(caldav_url, username=username, password=password.rstrip())
    principal = client.principal()
    calendars = principal.calendars()

    # Поиск и удаление задачи по UID
    for calendar in calendars:
        if calendar.name == 'testing_calendar':
            try:
                todo_item = calendar.todo_by_uid(todo_uid)
                if todo_item:
                    todo_item.delete()
                    return True
            except Exception as e:
                logger.error(f'Ошибка удаления задачи: {e}')
    return False

async def delete_todo(todo_uid):
    usernames, passwords = [], []

    # Чтение данных пользователей из файла
    with open('users_uncrypted', 'r', encoding='utf8') as f:
        lines = f.readlines()
        users_admin = await admins_id()
        for line in lines:
            user_info = line.strip().split(':')
            user_id_from_file = int(user_info[0])
            if user_id_from_file in users_admin:
                usernames.append(user_info[0])
                passwords.append(user_info[1])

    usernames, passwords = list(set(usernames)), list(set(passwords))  # Убираем дубликаты

    # Асинхронное выполнение блокирующих операций
    loop = asyncio.get_event_loop()
    with ThreadPoolExecutor() as pool:
        tasks = []
        for username, password in zip(usernames, passwords):
            # Создаем задачу для выполнения удаления в фоновом потоке
            tasks.append(loop.run_in_executor(
                pool, dav_client_blocking_call_for_delete_todo, caldav_url, username, password, todo_uid
            ))

        # Ждем завершения всех задач
        results = await asyncio.gather(*tasks)

    if any(results):
        logger.debug('Задача успешно удалена!')
    else:
        logger.debug('Ошибка при удалении задачи или задача не найдена.')



def iCaldav_event():
    # cal = iCalendar()
    event = cal.add('vevent')
    event.add('summary').value = 'Тест событие'
    event.add('dtstart').value = datetime(2024, 1, 11, 10,0)
    event.add('dtend').value = datetime(2024, 1, 11, 10, 30)
    # return cal.serialize()
    event = cal.serialize()
    logger.debug(event)
    url = caldav_url
    # async with aiohttp.ClientSession() as session:
    #     session.put(url, auth=(''))
    response = requests.put(url, auth=(os.getenv('CALDAV_ADMIN_USER', ''), os.getenv('CALDAV_ADMIN_PASSWORD', '')), data=event)
    response = requests.put(url, auth=(os.getenv('CALDAV_ADMIN_USER', ''), os.getenv('CALDAV_ADMIN_PASSWORD', '')), data=event)
    logger.debug(f'status_code {response.status_code}\n')
    logger.debug(response.text)

def ical_maketest():
    with caldav.DAVClient(
            url=caldav_url,
            username=username,
            password=password
            # headers=headers,  # Optional parameter to set HTTP headers on each request if needed
    ) as client:
        my_principal = client.principal()

        ## The principals calendars can be fetched like this:
        calendars = my_principal.calendars()

        my_new_calendar = my_principal.make_calendar(
            name="Test test test test"
        )
        try_make_event(my_new_calendar)


def try_make_event(calend):
    may_event = calend.save_event(
        dtstart=datetime(2024, 1, 11, 10,0),
        dtend=datetime(2024, 1, 11, 10,30),
        summary="Do the needful",
        rrule={"FREQ": "YEARLY"},
    )

def find_delete_calendar_demo(my_principal, calendar_name):
    """
    This example takes a calendar name, finds the calendar if it
    exists, and deletes the calendar if it exists.
    """
    ## Let's try to find or create a calendar ...
    try:
        ## This will raise a NotFoundError if calendar does not exist
        demo_calendar = my_principal.calendar(name="Test calendar from caldav examples")
        assert demo_calendar
        logger.debug(
            f"We found an existing calendar with name {calendar_name}, now deleting it"
        )
        demo_calendar.delete()
    except caldav.error.NotFoundError:
        ## Calendar was not found
        pass

async def get_basic_auth_header(username: str, password: str):
    credentials = f"{username}:{password}"
    encoded_credentials = base64.b64encode(credentials.encode("utf-8")).decode("utf-8")
    logger.debug(f'auth успешен?! {encoded_credentials}')
    return {"Authorization": f"Basic {encoded_credentials}"}

async def get_calendar_id(username: str, password: str):
    url = f"{caldav_url}{username}/"
    headers = {'ContentType': "text/plain;charset=UTF-8",
               **await get_basic_auth_header(username, password)}
    async with httpx.AsyncClient() as client:
        response = await client.request("PROPFIND", url, headers=headers)
        # logger.debug(f'response {response.content}')
        # return response
        xml_content = response.text

        logger.debug(f'')

        # Парсинг XML
        root = ET.fromstring(xml_content)
        namespaces = {
            'DAV': 'DAV:',
            'C': 'urn:ietf:params:xml:ns:caldav',
            'CR': 'urn:ietf:params:xml:ns:carddav',
            'ICAL': 'http://apple.com/ns/ical/',
            'RADICALE': 'http://radicale.org/ns/',
            'ns3': 'http://inf-it.com/ns/ab/'
        }

        # Находим первый <href> внутри первого <response>
        first_response = root.find("DAV:response", namespaces)
        if first_response is not None:
            first_href = first_response.find("DAV:href", namespaces)
            if first_href is not None:
                return first_href.text
        return None

async def add_event_request(event_data: str):
    usernames, passwords = [], []
    with open('users_uncrypted', 'r', encoding='utf8') as f:
        lines = f.readlines()
        for line in lines:
            # logger.debug(f'line in caldav {line}')
            for admin in await admins_id():
                if int(line.split(':')[0]) == admin:
                    usernames.append(line.split(':')[0])
                    passwords.append(line.split(':')[1])
            # if int(line.split(':')[0]) == int(user_id):
            #     usernames.append(line.split(':')[0])
            #     passwords.append(line.split(':')[1])
    usernames, passwords = list(set(usernames)), list(set(passwords))  # Убираем дубликаты
    logger.debug(f'usernames {usernames}\npasswords {passwords}')
    for username, password in zip(usernames, passwords):
        admin_req = DAVClient(caldav_url, username=username, password=str(password).rstrip())
        logger.debug(admin_req)
        principal = await admin_req.principal()
        choose_calendar = await principal.calendars()
        calend = choose_calendar[0]
        logger.debug(f'calend.name {calend.name}')
        # calend.d
        if calend.name == 'anastasi_nails':
            await calend.add_event(event_data)
            # logger.debug(cal1.to_ical().decode())
            await calend.add_todo(event_data)


async def delete_event_request(event_id: str, todo_id: str):
    if not ENABLE_CALDAV:
        return
    usernames, passwords = [], []
    logger.debug(f'event_id = {event_id}')
    with open('users_uncrypted', 'r', encoding='utf8') as f:
        lines = f.readlines()
        users_admin = await admins_id()
        for line in lines:
            # logger.debug(f'line in caldav {line}')
            for admin in users_admin:
                if int(line.split(':')[0]) == admin:
                    usernames.append(line.split(':')[0])
                    passwords.append(line.split(':')[1])
            # if int(line.split(':')[0]) == int(user_id):
            #     usernames.append(line.split(':')[0])
            #     passwords.append(line.split(':')[1])
    usernames, passwords = list(set(usernames)), list(set(passwords))  # Убираем дубликаты
    logger.debug(f'usernames {usernames}\npasswords {passwords}')
    for username, password in zip(usernames, passwords):
        logger.debug(f'user_delete_event {username}\npass {password}')
        client = DAVClient(caldav_url, username=username, password=str(password).rstrip())
        principal = await client.principal()
        choose_calendar = await principal.calendars()
        for calend in choose_calendar:
            logger.debug(f'calend {await calend.events()}')
            logger.debug(f'{calend.name}')
            if calend.name == schema:
                event_req = await calend.event_by_uid(str(event_id))
                logger.debug(f'event_req: {event_req}')
                await event_req.delete()
                delete_todo = await calend.todo_by_uid(str(todo_id))
                logger.debug(f'event_req: {delete_todo}')
                await delete_todo.delete()
                break

async def ics_file_for_user(user_id, user, date, service, uid_event, uid_todo, uid_alarm_todo, daily_reminder_alarm_uid):
    date_ready = date
    from icalendar import Calendar

    cal, cal1 = Calendar(), Calendar()

    cal.add('prodid', '-//PYVOBJECT//NONSGML Version 1//EN')
    cal.add('version', '2.0')
    cal.add('X-WR-CALNAME', 'VALUE=TEXT:anastasi_nails')
    cal.add('method', "REQUEST")
    cal1.add('prodid', '-//PYVOBJECT//NONSGML Version 1//EN')
    cal1.add('version', '2.0')
    cal1.add('X-WR-CALNAME', 'VALUE=TEXT:anastasi_nails')
    cal1.add('method', "REQUEST")

    # Добавление события
    event = Event()
    event.add('DTSTART', date_ready)
    event.add('DTEND', date_ready + timedelta(hours=2))
    event.add('UID', uid_event)
    event.add('SUMMARY', service)
    # event.add('LOCATION', vText("улица Баранова, с11\nМонино, Московская Область, Россия, 141170"))
    event.add('LOCATION', vText(await get_text_location()))
    # event.add('GEO', (55.839522, 38.203103))
    event.add('GEO', (os.getenv('LOCATION').split(',')[0], os.getenv('LOCATION').split(',')[1]))

    # Создание напоминаний
    alarm = Alarm()
    alarm.add("action", "DISPLAY")
    alarm.add('description', service)
    alarm.add("trigger", timedelta(hours=-1))
    alarm.add('UID', uid_alarm_todo)

    # Добавление второго напоминания
    second_alarm = Alarm()
    second_alarm.add("action", "DISPLAY")
    second_alarm.add('description', service)
    second_alarm.add("trigger", timedelta(days=-1))
    second_alarm.add('UID', daily_reminder_alarm_uid)

    # Добавление компонентов в календари
    event.add_component(alarm)
    event.add_component(second_alarm)
    cal.add_component(event)

    # Создание задачи
    todo = Todo()
    todo.add('dtstamp', datetime.now())
    todo.add('UID', uid_todo)
    todo.add('summary', service)
    todo.add('dtstart', date_ready)
    todo.add('due', date_ready + timedelta(hours=2))
    todo.add_component(alarm)
    cal1.add_component(todo)

    # if flag is False:
    event_ico = f'event_{user_id}_{date_ready.strftime("%d.%m_%Hh")}.ics'
    todo_ico = f'todo_{user_id}_{date_ready.strftime("%d.%m_%Hh")}.ics'

    path = await get_path_to_ics_files()

    # Сохранение файлов
    with open(Path(path, event_ico), 'wb') as f:
        f.write(cal.to_ical())
    with open(Path(path, todo_ico), 'wb') as f:
        f.write(cal1.to_ical())


    logger.info(f'Создан календарь на {date} {service} для {user}')
    return event_ico, todo_ico


