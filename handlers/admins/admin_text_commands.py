import asyncio
import io
import typing, locale
from pathlib import Path
from loader import logger

import aiofiles
from aiogram.types import FSInputFile, WebAppInfo, InputFile, BufferedInputFile
from aiogram.utils.media_group import MediaGroupBuilder

from get_path import get_path_prices, get_png_files
from handlers.commands import UserStates
from handlers.monts_dicts import month_dict_eng, month_eng_to_rus, month_get_digit, months_i

from loader import dp, bot
from utils.db_api.db_quick_commands import *
from aiogram.utils.keyboard import ReplyKeyboardBuilder, InlineKeyboardButton
from aiogram import types, Dispatcher, Router, F
from datetime import datetime, timedelta
from handlers.states_admin import AdminStates
from data import config
from calendar import monthrange
from aiogram.fsm.context import FSMContext
from aiogram.filters.state import State, StatesGroup
import pandas as pd
# from start import cancel_keyboard
from aiogram.utils.keyboard import InlineKeyboardBuilder

# from utils.notes import timezonelist

admin_text_com_router = Router()


# locale.setlocale(
#     category=locale.LC_ALL,
#     locale="Russian"  # Note: do not use "de_DE" as it doesn't work
# )

@admin_text_com_router.message.middleware()
async def middleware_mes_admin_filter(
        handler: typing.Callable[[types.Message, typing.Dict[str, typing.Any]], typing.Awaitable[typing.Any]],
        event: types.Message,
        data: typing.Dict[str, typing.Any]
):
    for admin in await admins_id():
        logger.debug(f'admin {admin}\nevent.from_user {event.from_user.id}')
        if event.from_user.id == admin:
            return await handler(event, data)
    logger.warning(f'Попытка доступа к функциям админа со стороны пользователя id {event.from_user.id}')


@admin_text_com_router.message(F.text == '➕ Добавить место')  # admin
async def addbut(message: types.Message, state: FSMContext):
    logger.info(f'запрос на Добавить место от @{message.from_user.username}')
    builder = InlineKeyboardBuilder()
    # months_eng = await month_get_digit()
    months_dig = await months_i()
    months_rus = await month_dict_eng('months_rus')
    for month_dig, month_rus in zip(months_dig, months_rus):
        builder.button(text=str(month_rus), callback_data=f'a_w;{month_dig}')
    builder.button(text='Отменить', callback_data='cancel')
    builder.adjust(2)
    message_id = await message.answer("Выберите месяц", reply_markup=builder.as_markup())
    await state.set_state(UserStates.transfer_mes)
    await state.update_data(transfer_mes=message_id.message_id)
    # await state.set_state(UserStates.continue_or_clen)


# @admin_text_com_router.message((F.from_user.id.in_({config.admins_id[0], config.admins_id[1]})) & (F.text == 'ВКЛ/ВЫКЛ запись'))
# async def turn_on_off(message: types.Message):
#     admin = config.admins_id[1]
#     # await
#     await turn_on_off_booking(5)
#     check = await select_option(5)
#     if check.status is True:
#         await bot.send_message(admin, 'Запись на следующий месяц <b>разблокирована</b>')
#         logger.info(f'Admin {message.from_user.username} включил запись на след месяц')
#     else:
#         await bot.send_message(admin, 'Запись на следующий месяц <b>заблокирована</b>')
#         logger.info(f'Admin {message.from_user.username} вык-лю-чил запись на след месяц')


# @typying.message(F.text.startswith('Картина;'), flags={'long_operation': 'upload_photo'})
# async def picture(message: types.Message, state: FSMContext):
#     logger.info(f'Запрос к DALLE 3 от {message.from_user.username}')
#     url_buttons = []
#     img_prompt = message.text.split(';')[1]
#     async with aiohttp.ClientSession() as session:
#         proxy_auth = aiohttp.BasicAuth(os.getenv('USER_PROXY'), os.getenv('PASSWORD_PROXY'))
#         data = {"model": "dall-e-3",
#                 "prompt": img_prompt,
#                 'n': 1,
#                 'style': 'natural',
#                 "size": "1024x1024"
#                 }
#         headers = {'Content-Type': 'application/json',
#                    "Authorization": f"Bearer {str(os.getenv('OPENAI_API_KEY'))}"}
#         # json_body = await
#         async with session.post("https://api.openai.com/v1/images/generations",
#                                proxy="http://proxy-host:port",
#                                 json=data,
#                                proxy_auth=proxy_auth,
#                                 headers=headers) as resp:
#             datas = await resp.json()
#             logger.debug(f'datas {datas}')
#             for data in datas.get('data'):
#                 url, caption = data.get('url'), data.get('revised_prompt')
#                 media_group = MediaGroupBuilder(caption=f'Описание: {caption}')
#                 media_group.add_photo(media=url)
#                 url_buttons.append(url)
#             # for url_
#             # total = datas.get('data')[0].get('url')
#             # resp = total.encode('utf-8').decode()
#         logger.debug(f'total {resp}')
#         return await bot.send_media_group(message.from_user.id, media_group.build())
#             # return await message.answer(f'{total}')

# @admin_text_com_router.message(F.text == 'Итоги года старт')
# async def year_results(message: types.Message):
#     # await message.answer('Итоги года пошли')
#     logger.info('ПОШЛИ ИТОГИ ГОДА ПОШЛИ-ПОШЛИ-ПОШЛИ')
#     builder = InlineKeyboardBuilder()
#     keyboard_buttons = ReplyKeyboardBuilder()
#     keyboard_buttons.button(text='✍🏻Записаться')
#     keyboard_buttons.button(text='📕Мои записи')
#     keyboard_buttons.button(text='🎉 Итоги года 🎉')
#     keyboard_buttons.adjust(1)
#     builder.button(text='🎉 Итоги года 🎉', web_app=WebAppInfo(url=f'{os.getenv("SITE_APP")}'))
#     for user in await select_users():
#         try:
#             await bot.send_message(user.id, 'Обновляяяяем кнопки', reply_markup=keyboard_buttons.as_markup(resize_keyboard=True))
#             await bot.send_message(user.id, "✨🎉 1, 2, 3 — к тебе итоги года пришли! 🎉✨\n\n"
#                                             "Узнай как ты провела красивый 2024 вместе со своим мастером", message_effect_id='5104841245755180586',
#                                    reply_markup=builder.as_markup())
#             logger.info(f'Сообщение отправлено пользователю {user.id} @{user.username} +{user.phone}')
#             await asyncio.sleep(4)
#         except Exception as e:
#             logger.warning(f'Ошибка отправки сообщения пользователю {user.id} {user.username}: {e}')
#             await set_block_user(user.id)
# await message.answer('Итоги года завершены')


# @admin_text_com_router.message(F.text == 'Тест итоги')
# async def year_results(message: types.Message):
#     logger.info('ТЕСТ ИТОГИ')
#     builder = InlineKeyboardBuilder()
#     keyboard_buttons = ReplyKeyboardBuilder()
#     keyboard_buttons.button(text='✍🏻Записаться')
#     keyboard_buttons.button(text='📕Мои записи')
#     keyboard_buttons.button(text='🎉 Итоги года 🎉')
#     keyboard_buttons.adjust(1)
#     await bot.send_message(message.from_user.id, "Обновляяяяем кнопки", reply_markup=keyboard_buttons.as_markup(resize_keyboard=True))
#     builder.button(text='🎉 Итоги года 🎉', web_app=WebAppInfo(url=f'{os.getenv("SITE_APP")}'))
#     await bot.send_message(message.from_user.id, "✨🎉 1, 2, 3 — к тебе итоги года пришли! 🎉✨\n\n"
#                                                  "Узнай как ты провела красивый 2024 вместе со своим мастером", message_effect_id='5104841245755180586',
#                            reply_markup=builder.as_markup())
# for admin in config.admins_id:
#     if message.from_user.id == admin:
#         await bot.send_message(message.from_user.id, "✨🎉 1, 2, 3 — к тебе итоги года пришли! 🎉✨\n\n"
#                                         "Узнай как ты провела красивый 2024 вместе со своим мастером", reply_markup=builder.as_markup())
#         await asyncio.sleep(10)


@admin_text_com_router.message(F.text == '🆓 Свободные места')
async def func_schedule_clients_without_book(message: types.Message):
    logger.info(f'Запрос от админа на остаток свободных окон от @{message.from_user.username}')
    # await send_telegram(f'Запрос от админа на остаток свободных окон от @{message.from_user.username}')
    spaces_free = await get_clients_with_spaces()
    logger.debug(f'spaces_free {spaces_free}')
    if spaces_free != '' or spaces_free == ' ':
        await bot.send_message(message.from_user.id, f'<b>Свободные места</b>\n\n{spaces_free}')
    else:
        await bot.send_message(message.from_user.id, 'Нет свободных мест')


@admin_text_com_router.message(F.text == '📅 Клиенты завтра')
async def tomorrow_clients(message: types.Message):
    logger.info(f'Admin {message.from_user.username} запрос на клиенты на завтра')
    date_tomorrow = datetime.now() + timedelta(days=1)
    days = await get_client_for_date(date_tomorrow)
    logger.debug(f'days {days}')
    if days == '':
        await message.answer('Завтра нет клиентов!')
    else:
        await message.answer(f'{date_tomorrow.strftime('%d %B %A')}\n\n{days}')
    return


@admin_text_com_router.message(F.text == '⚙️ Опции')
async def get_optoins(message: types.Message, state: FSMContext):
    logger.info(f'Запрос на опции от {message.from_user.username}')
    buttons = []
    options = await select_options()
    for option in options:
        # buttons.append(f'{option.name}: {option.status}')
        if option.status is False:
            marker = '❌'
        else:
            marker = '✔️'
        buttons.append([types.InlineKeyboardButton(text=f'{option.name_rus} {marker}',
                                                   callback_data=f'change;{option.name};{marker};{option.id}')])
    buttons.append([types.InlineKeyboardButton(text='Отменить', callback_data='cancel')])
    key = types.InlineKeyboardMarkup(inline_keyboard=buttons)
    prop_mes = await message.answer('Выберите опцию', reply_markup=key)
    await state.set_state(UserStates.admin_options)
    await state.update_data(admin_options=prop_mes.message_id)


@admin_text_com_router.message(F.text == '🛠️ Настройки проекта')
async def project_settings(message: types.Message, state: FSMContext):
    logger.info(f'Запрос на настройки проекта от {message.from_user.username}')
    builder = InlineKeyboardBuilder()
    builder.button(text='Изменить локацию', callback_data='settings_add_location')
    builder.button(text='Изменить приветствие', callback_data='settings_add_greetings')
    builder.button(text='Отменить', callback_data='cancel')
    await message.answer('Выберите действие', reply_markup=builder.as_markup())
    # await state.set_state(UserStates.project_settings)


@admin_text_com_router.message(F.text == 'Статистика 📊')
async def get_statistics(message: types.Message):
    logger.info(f'Запрос на статистику от {message.from_user.username}')
    tariff = await select_prop(3)
    if tariff is None or tariff.options != 'premium':
        return await message.answer('Это премиум функция')
    days_qnt_ready = 0
    users_qnt = len(await select_users())
    awaiting_users_qnt = len(await select_users_from_awaiting_users())
    archive = len(await select_archive())  #записей в архиве
    autobooks_qnt = len(await select_autobook_records())  #количество успешных операций работы автозаписи
    # for month in await months_table_list(): #Количество за
    #     days_db_qnt = await select_days_db(month)
    #     days_qnt_ready = days_qnt_ready + len(days_db_qnt)
    active_books_qnt = await get_active_books_qnt()  #количество активных записей
    canceletion_qnt = await count_canceletion_books()  #подсчет количества отменненных записей клиентами
    for admin in await admins_id():
        if message.from_user.id == admin:
            await message.answer(f'Всего пользователей: {users_qnt}\n'
                                 f'В списке ожидания: {awaiting_users_qnt}\n'
                                 f'Архив записей: {archive}\n'
                                 f'Записей с помощью автозаписи: {autobooks_qnt}\n'
                                 f'Активные записи: {active_books_qnt}\n'
                                 f'Отмененные записи: {canceletion_qnt}\n')
            # await state.set_state(UserStates.admin_statistics)


@admin_text_com_router.message(F.text == '🚫 Черный список')
async def blacklist(message: types.Message, state: FSMContext):
    logger.info(f'Запрос к черному списку {message.from_user.username}')
    buttons = []
    buttons.append([types.InlineKeyboardButton(text="Добавить в список", callback_data="add_bl")])
    buttons.append([types.InlineKeyboardButton(text="Удалить из списка", callback_data="del_bl")])
    buttons.append([types.InlineKeyboardButton(text="Просмотреть список", callback_data="list_bl")])
    keyboard = types.InlineKeyboardMarkup(inline_keyboard=buttons)
    await message.answer('Выберите действие', reply_markup=keyboard)
    await state.set_state(UserStates.blacklist)


@admin_text_com_router.message(F.text == '📅 Клиенты сегодня')
async def todays_cliens(message: types.Message):
    logger.info(f'Запрос на "Клиенты сегодня" от @{message.from_user.username}')
    await send_telegram(f'Запрос на "Клиенты сегодня" от @{message.from_user.username}')
    date_today = datetime.now()
    date_today = datetime(date_today.year, date_today.month, date_today.day)
    days = await get_client_for_date(date_today)
    logger.debug(f'days {days}')
    if days == '':
        await message.answer('Сегодня нет клиентов!')
    else:
        await message.answer(f'{date_today.strftime('%d %B %A')}\n\n{days}')

    return
    # if day == date_today:
    #     table_props = await select_database_by_day(table, day)
    #     id_client = table_props.client_id.split(';')
    #     username_client = table_props.client_username.split(';')
    #     fullname_client = table_props.client_fullname.split(';')
    #     admin_time = table_props.admin_time.split(';')
    #     services = table_props.service_type.split(';')
    #     for id, username, fullname, time, service in zip(id_client, username_client, fullname_client, admin_time, services):
    #         logger.debug(f'id_client {id_client}')
    #         if id != ' ':
    #             if username == '@None' or username == '@false':
    #                 user = await select_user(int(id))
    #                 notes.append(f'🕑<b>{time}</b> {fullname} 📞 {user.phone} {service}')
    #             else:
    #                 if id != '':
    #                     notes.append(f'🕑<b>{time}</b> {fullname} {username} {service}')

    # try:
    #     if notes == []:
    #         await message.answer('Сегодня нет клиентов!')
    #     else:
    #         await message.answer(str('\n'.join(notes)))
    # except Exception as e:
    #     await message.answer(f'Сегодня клиентов нет, скорее всего. Exception as {e}')


# @admin_text_com_router.message((F.from_user.id == f'{config.admins_id}') and (F.text == 'Вкл/выкл автозапись'))

@admin_text_com_router.message(F.text == '🛎️ Услуги')
async def services(message: types.Message, state: FSMContext):
    service_types = await select_servicetypes()
    delete_button, details = [], []
    # delete_button.append([types.InlineKeyboardButton(text='Удалить', callback_data='service_delete_')])
    key = types.InlineKeyboardMarkup(inline_keyboard=delete_button)
    for service_type in service_types:
        builder = InlineKeyboardBuilder()
        # delete_button.append([types.InlineKeyboardButton(text='Удалить', callback_data=f'service_delete_{service_type.id}')])
        builder.button(text='Удалить', callback_data=f'service_delete_{service_type.id}')
        await message.answer('Имя услуги: <b>' + service_type.name + '</b>\n'
                                                                     'Стоимость услуги: <b>' + str(
            service_type.price) + '</b>\n'
                                  'Процент пропорции услуги: <b>' + str(service_type.proportion) + '</b>\n'
                                                                                                   'Cтатус пропорции: <b>' + str(
            service_type.proportion_status) + '</b>',
                             reply_markup=builder.as_markup(), parse_mode="HTML")
    details.append([types.InlineKeyboardButton(text='Добавить', callback_data='service_add')])
    reply = types.InlineKeyboardMarkup(inline_keyboard=details)
    await message.answer('Дополнительно', reply_markup=reply)
    # await state.set_state(UserStates.service_additionally)


@admin_text_com_router.callback_query(F.data.startswith('service_'))
async def add_service(message: types.CallbackQuery, state: FSMContext):
    if message.from_user.id not in await admins_id():
        logger.warning(f'Попытка вызова админ-действия service_* со стороны id {message.from_user.id}')
        return
    buttons = []
    data = message.data.split('_')[1]
    logger.debug(f'data service_zxcxx {data}')
    buttons.append([types.InlineKeyboardButton(text='Отменить', callback_data='cancel')])
    if data == 'delete':
        id = message.data.split('_')[2]
        await delete_service_by_id(int(id))
        await message.answer('Услуга успешно удалена')
    elif data == 'add':
        key = types.InlineKeyboardMarkup(inline_keyboard=buttons)
        await message.message.answer('Введите <b>название</b> услуги', reply_markup=key)
    await state.set_state(UserStates.service_add)


# @admin_text_com_router.message(F.text == 'Удалить услугу')
# async def delete_service(message: types.Message, state: FSMContext):
#     buttons, id = [], 1
#     buttons.append([types.InlineKeyboardButton(text='Отменить', callback_data='cancel')])
#     key = types.InlineKeyboardMarkup(inline_keyboard=buttons)
#     service_types = await select_servicetypes()
#     for service_type in service_types:
#         buttons.append([types.InlineKeyboardButton(text=service_type.name, callback_data=f'service_{id}')])
#         id += 1
#     await message.answer('Выберите услугу, которую нужно удалить', reply_markup=key)
#     # await state.set_state(UserStates.service_add)

# @admin_text_com_router.message(F.startswith('service_'))
# async def service_delete(message: types.Message, state: FSMContext):
#     id = message.text.split('_')[1]
#     await delete_service_by_id(int(id))
#     await message.answer('Услуга успешно удалена')
#     await state.clear()


@admin_text_com_router.message(F.text == 'Автооткрытие окна настройка')
async def settings_autoopen(message: types.Message, state: FSMContext):
    await message.answer('Введите дату и время в формате: "21:00;25"')
    await state.set_state(AdminStates.autoopen_book)


# @admin_text_com_router.message(F.text == 'Выгрузить логи')
# async def get_logs(message: types.Message):
#     logger.info(f'Запрошены логи пользователем id {message.from_user.id} {message.from_user.username} {message.from_user.full_name}')
#     file = FSInputFile(Path('logs.txt'),
#                        filename=f"logs {datetime.now().strftime('%d.%m.%Y')}.txt")
#     # with open(Path('logs.txt'), 'r', )
#     # with open('logs_archive.txt', 'w', encoding='utf8') as archive:
#     #     archive.write('')
#     # if message.from_user.id == config.admins_id[1]:
#     #     await bot.send_document(config.admins_id[0], file, caption='Логи успешно выгружены')
#     await bot.send_document(message.from_user.id, file, caption='Логи успешно выгружены')

@admin_text_com_router.message(F.text == 'Выгрузить базу данных')
async def download_database(message: types.Message):
    logger.info(
        f'Запрошена база данных пользователем id {message.from_user.id} {message.from_user.username} {message.from_user.full_name}')
    id_str, users_id, users_username, users_names, users_data_reg, users_last_activity, books, quantity_canc, phone = 0, [], [], [], [], [], [], [], []
    users = await select_users()
    for user in users:
        id_str += 1
        users_id.append(user.id)
        users_username.append(user.username)
        users_names.append(user.name)
        users_data_reg.append(user.register_date)
        users_last_activity.append(user.last_activity)
        books.append(user.books)
        quantity_canc.append(user.quantity_canceletion)
        phone.append(user.phone)
    df = pd.DataFrame({'id': id_str,
                       'user_id': users_id,
                       'Никнейм': users_username,
                       'Имя': users_names,
                       'Дата регистрации': users_data_reg,
                       'Последняя активность': users_last_activity,
                       'Записи': books,
                       'Телефон': phone,
                       'Количество отмен': quantity_canc})
    df.to_excel(Path('docs', f'users {datetime.now().strftime("%d.%m.%Y")}.xlsx'), sheet_name='users', index=False)
    file = FSInputFile(Path('docs', f'users {datetime.now().strftime("%d.%m.%Y")}.xlsx'),
                       filename=f"users {datetime.now().strftime('%d.%m.%Y')}.xlsx")
    await bot.send_document(message.from_user.id, file, caption='Список пользователей')
    # await message.answer_document(file, caption='Список пользователей')
    # dump_filename = Path('')
    # pg_dump_cmd = [
    #     'pg_dump',
    #     f'--host={os.getenv("HOST")}',
    #     f'--port={os.getenv("PORT")}',
    #     f'--dbname={os.getenv("database")}',
    #     f'--username={os.getenv("user")}',
    #     f'--password={os.getenv("password")}',
    #     '--file=dump.sql',
    # ]
    # subprocess.run(pg_dump_cmd, check=True)


@admin_text_com_router.message(F.text == '🗑️ Удалить место/запись')
async def dek_book_client(message: types.Message, state: FSMContext):
    # logger.info(f'Пользователь {message.from_user.username} выбрал "Удалить запись клиента"')
    # await send_telegram(f'Пользователь {message.from_user.username} выбрал "Удалить запись клиента"')
    # months = []
    # inl_delete = await month_dict_eng('months_eng')
    # months_rus = await month_dict_eng('months_rus')
    # for month, months_rus in zip(inl_delete, months_rus):
    #     months.append([types.InlineKeyboardButton(text=str(months_rus), callback_data=str(month))])
    # key = types.InlineKeyboardMarkup(inline_keyboard=months)
    # await message.answer("Выберите месяц", reply_markup=key)
    # await state.set_state(AdminStates.manual_delete_user)

    logger.info(f'запрос на удалить запись окна от {message.from_user.username}')
    builder = InlineKeyboardBuilder()
    # months_eng = await month_get_digit()
    months_dig = await months_i()
    months_rus = await month_dict_eng('months_rus')
    for month_dig, month_rus in zip(months_dig, months_rus):
        builder.button(text=str(month_rus), callback_data=f'delUser;{month_dig}')
    builder.button(text='Отменить', callback_data='cancel')
    builder.adjust(2)
    message_id = await message.answer("Выберите месяц", reply_markup=builder.as_markup())
    await state.set_state(UserStates.transfer_mes)
    await state.update_data(transfer_mes=message_id.message_id)


@admin_text_com_router.message(F.text == '📣 Рассылка')
async def mailing(message: types.Message, state: FSMContext):
    logger.info(f'Выбрана рассылка от {message.from_user.username}')
    buttons = []
    buttons.append([types.InlineKeyboardButton(text='Отменить', callback_data='cancel')])
    # buttons.append([types.InlineKeyboardButton(text='Следующий месяц', callback_data='month_next')])
    keyboard = types.InlineKeyboardMarkup(inline_keyboard=buttons)
    await message.answer(
        'Отправьте сообщение для рассылки. Внимание! Отправленную рассылку удалить <b>невозможно</b>',
        reply_markup=keyboard)
    await state.set_state(UserStates.mail)


@admin_text_com_router.message(F.text == '💲 Прайс настройки')
async def price_settings(message: types.Message, state: FSMContext):
    logger.info(f'Запрос на настройки прайса от {message.from_user.username}')
    png_files = await get_png_files_from_db('price')
    print(f'png_files {png_files}')
    for file in png_files:
        print(f'png_FILE {png_files}')
        builder = InlineKeyboardBuilder()
        logger.debug(f'Обрабатывается файл: {file.image_name}')
        # Создаем объект BytesIO на основе бинарных данных из БД
        image_bytes = io.BytesIO(file.image_data)
        image_bytes.name = file.image_name  # задаем имя файла
        # Получаем байтовое представление данных и создаем BufferedInputFile
        image = BufferedInputFile(image_bytes.getvalue(), file.image_name)
        # Используем file.id в callback_data для дальнейшей идентификации файла при удалении
        builder.button(text='Удалить', callback_data=f'portfolio;{file.id}')
        await message.answer_photo(image, reply_markup=builder.as_markup())
    await message.answer('Для добавления прайса отправьте изображение сюда в чат')
    await state.set_state(UserStates.change_price)


@admin_text_com_router.message(F.text == '📸 Портфолио настройки')
async def portfolio_settings(message: types.Message, state: FSMContext):
    logger.info(f'Запрос на настройки портфолио от {message.from_user.username}')
    png_files = await get_png_files_from_db('portfolio')
    for file in png_files:
        builder = InlineKeyboardBuilder()
        logger.debug(f'Обрабатывается файл: {file.image_name}')
        # Создаем объект BytesIO на основе бинарных данных из БД
        image_bytes = io.BytesIO(file.image_data)
        image_bytes.name = file.image_name  # задаем имя файла
        # Получаем байтовое представление данных и создаем BufferedInputFile
        image = BufferedInputFile(image_bytes.getvalue(), file.image_name)
        builder.button(text='Удалить', callback_data=f'portfolio;{file.id}')
        await message.answer_photo(image, reply_markup=builder.as_markup())
    await message.answer('Для добавления фото в портфолио отправьте изображение сюда в чат')
    await state.set_state(UserStates.change_portfolio)

    # await f.write(file + '\n')

    # logger.info(f'Пользователь {message.from_user.username} выбрал "Настройки прайса"')
    # await send_telegram(f'Пользователь {message.from_user.username} выбрал "Настройки прайса"')
    # buttons = []
    # FSInputFile()
    # buttons.append([types.InlineKeyboard
