from pathlib import Path

from aiogram.types import FSInputFile

from data.config import admins_id
from get_path import get_path_to_ics_files
from loader import logger
import typing
from datetime import datetime
import random

from aiogram import types, Router, F
from aiogram.fsm.context import FSMContext
from aiogram.utils.keyboard import InlineKeyboardBuilder

from handlers.chanel import send_telegram
from handlers.commands import UserStates
from handlers.monts_dicts import for_admin_manual, month_eng_to_rus, get_weekday, \
    months_i, month_dict_eng, buts_list, weekday_translate, translate_month
from data import config
from handlers.filters import AdminRecordUser, Choose_service_type_manual
from handlers.schedulers.tech_func import greetings, admin_dates_time_schedule
from handlers.states_admin import AdminStates
from loader import bot
from utils.caldav_func import add_event, delete_event_request
from utils.db_api.db_quick_commands import select_servicetypes, select_user, select_users, \
    data_base_book_user_by_admin, select_day_without_time_and_users, select_books_by_user_id, delete_date_book, \
    select_days_db, select_days_for_choosing_places, select_day_time_and_users, select_option
from aiogram.filters.state import State, StatesGroup
# from backend.handlers.states import states_router

from handlers.filters import List_changer

admin_record_user = Router()
list_changer = List_changer()
# locale.setlocale(
#     category=locale.LC_ALL,
#     locale="Russian"  # Note: do not use "de_DE" as it doesn't work
# )


class Admin_record_manual(StatesGroup):
    admin_enter_info = State()
    admin_pre_info_set = State()
    change_list = State()
    change_list_blacklist = State()
    count = State()
    admin_broadcast = State()
    admtime = State()
    admtime_delete = State()
    adser = State()
    confirm_record = State()
    confirm_delete = State()
    delete_opt = State()
    admin_delete_book_user = State()

@admin_record_user.message.middleware()
async def admin_record_user_(handler: typing.Callable[[types.Message, typing.Dict[str, typing.Any]], typing.Awaitable[typing.Any]],
    message: types.Message,
    data: typing.Dict[str, typing.Any]):
    for admin in await admins_id():
        if message.from_user.id == admin:
            return await handler(message, data)
    kb_users = [
        [types.KeyboardButton(text='✍🏻Записаться')],
        [types.KeyboardButton(text='📕Мои записи')]
    ]
    keyboard = types.ReplyKeyboardMarkup(keyboard=kb_users, resize_keyboard=True)

# @admin_record_user.message(F.text.startswith('Слот'))
# async def add_window(message: types.Message, state: FSMContext):
#     check_request_data = f'{message.text.split(" ")[1]} {message.text.split(" ")[2]}'
#     logger.debug(f'check_data {check_request_data}')
#     date_target = datetime.strptime(check_request_data, '%d.%m %H:%M')
#     logger.debug(f'date_target_{date_target.month}')
#     table = await get_table_for_delete(str(date_target.strftime('%B')).lower())
#     if await date_base_month_manual(str(date_target.strftime('%H:%M')), table, date_target.day) is True:
#         await message.answer(f'Окно на {date_target.day} {date_target.strftime("%B")} {str(date_target.strftime("%H:%M"))} успешно добавлено')
#         logger.info(f'Окно на {date_target.day} {date_target.strftime("%B")} {str(date_target.strftime("%H:%M"))} успешно добавлено админом {message.from_user.username}')
#     else:
#         await message.answer('Что-то пошло не так')


@admin_record_user.message(F.text == '📝 Записать пользователя')
async def admin_start_record_user(message: types.Message, state: FSMContext):
    logger.info(f'Выбрана команда записать пользователя от {message.from_user.username}')
    await message.answer('Для записи пользователя, перешлите сюда любое его сообщение или отправьте его контакт')
    # builder = InlineKeyboardBuilder()
    # buttons, i, n, a, count, usernames, names, phones = [], 0, 1, 0, [], [], [], []
    # users = await select_users()
    # for user in users:
    #     list_changer.update_count(user.id)
    #     list_changer.update_usernames(user.username)
    #     list_changer.update_names(user.name)
    #     list_changer.update_phones(user.phone)
    # for user in users:
    #     logger.debug(f'IiI {i}')
    #     builder.button(
    #         text=f'{user.username} {user.name} 📞 {user.phone}',
    #         callback_data=AdminRecordUser(user_id=user.id).pack())
    #     if i == 90:
    #         break
    #     i += 1
    # builder.adjust(1)
    # builder.row(types.InlineKeyboardButton(text='⬅️', callback_data='action_back'),
    #             types.InlineKeyboardButton(text='➡️', callback_data=f'action_next'))
    # builder.row(types.InlineKeyboardButton(text='Отменить', callback_data='cancel'))
    # logger.debug(f'i after cycle {i}')
    # id_message = await message.answer('Выберите пользователя', reply_markup=builder.as_markup())
    # await state.set_state(Admin_record_manual.change_list)
    # await state.update_data(change_list=f'{i};{id_message.message_id}')

# @admin_record_user.callback_query(F.data.startswith('action_'), Admin_record_manual.change_list)
# async def change_list_admin(message: types.CallbackQuery, state: FSMContext):
#     builder, n = InlineKeyboardBuilder(), 1
#     action_type = message.data.split('_')[1]
#     data = await state.get_data()
#     # logger.debug(f'get_quantity_rows_users {await get_quantity_rows_users()}')
#     list_var = str(data['change_list'])
#     # count, usernames, names, phones = list(count.split(';')[0]), list(count.split(';')[1]), list(count.split(';')[2]), list(count.split(';')[3])
#     list_var, id_message = int(list_var.split(';')[0]), list_var.split(';')[1]
#     # logger.debug(f'count {count}')
#     count, usernames, names, phones = list_changer.get_all_list_changer()
#     logger.debug(f'count {count} \nusernames {usernames},\nnames {names},\nphones {phones}')
#     users = await select_users()
#     if action_type == 'next':
#         logger.debug(f'list {list_var}')
#         quantity_iteration = int(list_var)
#         # list += 90
#         logger.debug(f'range {range(list_var, len(users))}\ncount {count}')
#         count_len = len(count)
#         for i, user_id, username, name, phone in zip(range(count_len), count, usernames, names, phones):
#             logger.debug(f'I {i}')
#             try:
#                 logger.debug(f'{list_var} >= {int(i)} <= {list_var+87}')
#                 # if list >= int(i) <= list+87:
#                 if list_var <= int(i) <= list_var+87:
#                     # logger.debug(f'COUNT {count}')
#                     # user = await select_user(count[i])
#                     # logger.debug('УСПЕХ')
#                     # if count >= list:
#                     # if user.id in range(list, len(users)):
#                     logger.debug(f'iii {quantity_iteration}\nuser_id {user_id}\nusername {username}\nname {name}')
#                     builder.button(
#                         text=f'{username} {name} 📞 {phone}',
#                         callback_data=AdminRecordUser(user_id=int(user_id)).pack())
#                     if quantity_iteration == int(list_var)+90: #90 - максимум инлайн кнопок от телеги
#                         list_var = quantity_iteration
#                         break
#                     quantity_iteration += 1
#                 # count += 1
#             except KeyError as e:
#                 logger.debug(f'Исключение при кнопке "вперед" {e}')
#         list_var += 87
#     elif action_type == 'back':
#         logger.debug(f'list {list_var}')
#         quantity_iteration = int(list_var)
#         logger.debug(f'range {range(list_var, len(users))}\ncount {count}')
#         list_var -= 87
#         count_len = len(count)
#         for i, user_id, username, name, phone in zip(range(count_len), count, usernames, names, phones):
#             logger.debug(f'I {i}')
#             # if quantity_iteration >= int(i) >= quantity_iteration-87:
#             logger.debug(f'{list_var - 87} <= {int(i)} <= {list_var}')
#             if list_var-87 <= int(i) <= list_var:
#                 # logger.debug(f'COUNT {count}')
#                 logger.debug(f'iii {quantity_iteration}')
#                 builder.button(
#                     text=f'{username} {name} 📞 {phone}',
#                     callback_data=AdminRecordUser(user_id=user_id).pack())
#                 # if quantity_iteration == int(i) + 90:  # 90 - максимум инлайн кнопок от телеги
#                 #     list = quantity_iteration
#                 #     break
#                 quantity_iteration -= 1
#         # list -= 87
#     builder.adjust(1)
#     builder.row(types.InlineKeyboardButton(text='⬅️', callback_data='action_back'),
#                 types.InlineKeyboardButton(text='➡️', callback_data=f'action_next'))
#     builder.button(text='Отменить', callback_data='cancel')
#     id_message = await message.message.edit_reply_markup(inline_message_id=id_message, reply_markup=builder.as_markup())
#     await state.update_data(change_list=f'{list_var};{id_message.message_id};{count}')


# @admin_record_user.callback_query(AdminRecordUser.filter())
# async def admin_record_filter(message: types.Message, callback_data: AdminRecordUser, state: FSMContext):
#     # user_id = callback_data.user_id
#     buttons = []
#     servicetypes = await select_servicetypes()
#     user = await select_user(callback_data.user_id)
#     json_obj = {'username': user.username, 'name': user.name, 'id': callback_data.user_id}
#     await state.set_state(Admin_record_manual.admin_pre_info_set)
#     await state.update_data(admin_pre_info_set=json_obj)
#     # user_check = await select_user(message.from_user.id)
#     for service_type in servicetypes:
#         buttons.append([types.InlineKeyboardButton(
#             text=f'{service_type.name}',
#             callback_data=Choose_service_type_manual(name=service_type.name,
#                                               price=int(service_type.price),).pack())])
#     keyboard = types.InlineKeyboardMarkup(inline_keyboard=buttons)
#     await bot.send_message(message.from_user.id, f"{await greetings()} \n\nВыберите услугу", reply_markup=keyboard)
#     # await state.set_state(UserStates.state_for_transfer)
#
# @admin_record_user.callback_query(Choose_service_type_manual.filter())
# async def admin_record_manual(message: types.CallbackQuery, state: FSMContext, callback_data: Choose_service_type_manual):
#     await message.message.answer('Введите дату и время записи в виде <b>16.09. 14:37</b>')
#     await state.set_state(Admin_record_manual.admin_enter_info)
#     json_obj = {'name_service': callback_data.name, 'price_service': callback_data.price}
#     await state.update_data(admin_record_user=json_obj)

# @admin_record_user.message(Admin_record_manual.admin_enter_info)
# async def admin_record_get_data(message: types.Message, state: FSMContext):
#     buttons = [[types.InlineKeyboardButton(text='📅 Добавить в календарь Android', callback_data='cal_android')],
#                [types.InlineKeyboardButton(text='📅 Добавить в календарь iOS', callback_data='cal_ios')]]
#     key = types.InlineKeyboardMarkup(inline_keyboard=buttons)
#     logger.debug(message.text)
#     data = await state.get_data()
#     user_json = data['admin_pre_info_set']
#     service_json = data['admin_record_user']
#     user_id = user_json.get('id')
#     day, month, time = message.text.split('.')[0], message.text.split('.')[1], message.text.split(' ')[1]
#     logger.debug(f'month111 in record_manual {month}')
#     month_name = await for_admin_manual(month)
#     logger.debug(f'month_name in record_manual {month_name}')
#     month_name_rus = await month_eng_to_rus(month_name)
#     month = await get_table_for_delete(month_name)
#     # user_id = AdminRecordUser.user_id
#     service_type = service_json.get('name_service')
#     logger.debug(f'day {day}\nmonth {month}\ntime {time}\nuser_id {user_id}\nservice_type {service_type}')
#     status, day, time, service_type, username, name, phone, event_uid_var, alarm_uid_var,\
#     todo_uid_var, second_alarm_uid, daily_reminder_alarm_uid = await manual_admin_record(day, month, time, user_id, service_type, month)
#     if status is True:
#         user_prop = await select_user(user_id)
#         # if user_prop.phone is '':
#         #     return ''
#         # else:
#         #     return user_prop.phone
#         phone = ''.join([user_prop.phone.strip()] if user_prop.phone else [])
#         week_day = await get_weekday(month_name_rus, day)
#         for admin in config.admins_id:
#             await bot.send_message(admin, f'@{user_prop.username} {user_prop.name} '
#                                           f'{phone} был успешно записан на {day} {month_name_rus} на {service_type}')
#         logger.info(f'Администратор {message.from_user.username} записал пользователя {user_id} {user_prop.username} '
#                      f'{user_prop.name} {phone} на {service_type} в {time} {day} {month_name_rus} {week_day}')
#         try:
#             event_ico, todo_ico = await add_event(int(user_id),
#                                 month=month_name_rus, #должен быть на русском
#                                 day=day,
#                                 time=time,
#                                 service=service_type,
#                                 name=name,
#                                 username_user=username,
#                                 uid_event=event_uid_var,
#                                 uid_alarm_todo=todo_uid_var,
#                                 uid_todo=todo_uid_var,
#                                 uid_second_alarm=second_alarm_uid,
#                                 daily_reminder_alarm_uid=daily_reminder_alarm_uid)
#             await bot.send_message(int(user_id),
#                                    f'Ура!🎉 Вы были записаны на 🗓️{day} {month_name_rus} в 🕑{time} ({week_day}) на {service_type}.\n'
#                                    f'Мастер @{message.from_user.username} {message.from_user.full_name}', reply_markup=key)
#         except Exception as e:
#             logger.info(f'Ошибка добавления записи в календарь as {e}')
#     else:
#         await message.answer('Что-то пошло не так')
#     await state.clear()
#     await state.set_state(UserStates.add_calendar_device)
#     await state.update_data(add_calendar_device=f'{event_ico};{todo_ico}')

@admin_record_user.callback_query(F.data.startswith('adm_conf;'))
async def select_service_type_by_admin(message: types.CallbackQuery, state: FSMContext):
    builder = InlineKeyboardBuilder()
    logger.debug(f'CALLBACK QUERRY РАБ {message.data}')
    if message.data.split(';')[1] == 'record':
        user_id = message.data.split(';')[2]
        for service in await select_servicetypes():
            builder.button(text=f'{service.name}', callback_data=f'ad_ser;{service.name}')
        await message.message.answer('Выберите тип услуги:', reply_markup=builder.as_markup())
        await state.set_state(Admin_record_manual.adser)
        await state.update_data(adser=user_id)
    elif message.data.split(';')[1] == 'watch':
        # books = []
        user_id = message.data.split(';')[2]
        users_props = await select_books_by_user_id(int(user_id))
        logger.debug(f'user_props {users_props}')
        for user_props in users_props:
            # books.append(user_props.date.strftime('%d %B %H:%M'))
            builder.button(text=user_props.date.strftime('%d %B %H:%M'), callback_data=f'2adm_conf;{user_id};{user_props.date}')
        builder.adjust(1)
        await message.message.answer('Записи', reply_markup=builder.as_markup())
        await state.set_state(Admin_record_manual.admin_delete_book_user)
        await state.update_data(admin_delete_book_user=user_id)

@admin_record_user.callback_query(F.data.startswith('2adm_conf'))
async def admin_book_2(message: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    builder = InlineKeyboardBuilder()
    user_id = data.get('admin_delete_book_user')
    date = datetime.strptime(message.data.split(';')[2], '%Y-%m-%d %H:%M:%S')
    # if message.data.split(';')[1] == 'watch':
    logger.info(f'admin {message.from_user.id} просматривает пользователя')
    builder.button(text='✅ Да', callback_data=f'yes;2adm_conf')
    builder.button(text='❌ Отменить', callback_data='cancel')

    user = await select_user(user_id)
    await message.message.edit_text(f'Удалить запись клиента @{user.username} {user.phone} на {date.strftime("%d %B %H:%M")}?',
                                     reply_markup=builder.as_markup())
    cargo = {'date': message.data.split(';')[2],
             'user_id': user_id}
    await state.update_data(admin_delete_book_user=cargo)
    # user_id = message.data.split(';')[2]
    # await message.message.answer(f'Событие на {date.strftime("%d %B %Y")} в {date.strftime("%H:%M")}, пользователь {user_id}')

@admin_record_user.callback_query(F.data == 'yes;2adm_conf', Admin_record_manual.admin_delete_book_user)
async def admin_book_delete(message: types.CallbackQuery, state: FSMContext):
    # user_id = message.data.split(';')[2]
    data = await state.get_data()
    data = data['admin_delete_book_user']
    date = datetime.strptime(data.get("date"), '%Y-%m-%d %H:%M:%S')
    await delete_date_book(date, int(data.get("user_id")))
    user = await select_user(int(data.get("user_id")))
    await message.message.answer(f'Запись на {date.strftime("%d %B %H:%M")} пользователя @{user.username} {user.name} удалена')
    await bot.send_message(user.id, f'{await greetings()}\n\nВаша запись на\n\n{date.strftime("%d %B %H:%M")}\n\nбыла успешно удалена администратором '
                                    f'@{message.from_user.username}')



@admin_record_user.callback_query(F.data.startswith('ad_ser'))
async def admin_record_action(message: types.CallbackQuery, state: FSMContext):
    service = message.data.split(';')[1]
    get_data = await state.get_data()
    user_id = get_data.get('adser')
    # if message.data.split(';')[1] == 'record':
    logger.info(f'admin {message.from_user.id} записывает пользователя')
    # user_id = message.data.split(';')[2]
    builder = InlineKeyboardBuilder()
    # months_eng = await month_get_digit()
    months_dig = await months_i()
    months_rus = await month_dict_eng('months_rus')
    for month_dig, month_rus in zip(months_dig, months_rus):
        logger.debug(f'month {month_rus} и digit {month_dig}')
        builder.button(text=str(month_rus), callback_data=f'a_man;{month_dig}')
    builder.button(text='Отменить', callback_data='cancel')
    builder.adjust(2)
    message_prop = await message.message.edit_text("Выберите месяц", reply_markup=builder.as_markup())
    await state.set_state(Admin_record_manual.admin_broadcast)
    await state.update_data(admin_broadcast={'message_id': message_prop.message_id, 'user_id': user_id, 'service': service})

@admin_record_user.callback_query(F.data.startswith('a_man'))
async def init_record_manual(message: types.CallbackQuery, state: FSMContext):
    get_data = await state.get_data()
    data = get_data['admin_broadcast']
    message_id, user_id, service = data.get("message_id"), data.get('user_id'), data.get('service')
    month_dig, buttons = message.data.split(';')[1], []
    # logger.debug(f'month_dig {month_dig}')
    keyboard = await admin_dates_time_schedule(int(month_dig), True)
    message_props = await message.message.edit_text('Выберите дату', reply_markup=keyboard)
    # await state.set_state(UserStates.continue_or_clen)  # Лень переименовывать стейт, поэтому такое название. Здесь ID сообщения
    await state.update_data(admin_broadcast={'message_id': message_props.message_id, 'user_id': user_id,
                                             'service': service})


@admin_record_user.callback_query(F.data.startswith('deladmin')) #Для записи через reply message
async def rec_manual(message: types.CallbackQuery, state: FSMContext):
    date = message.data.split(';')[1] #date_obj.strftime('%Y-%m-%d')
    datetime_info = datetime.strptime(date, '%Y-%m-%d')
    get_data = await state.get_data()
    id_mes_choosing_day, id_user_mes, service = get_data['admin_broadcast'].get('message_id'), get_data['admin_broadcast'].get('user_id'), get_data['admin_broadcast'].get('service')
    await bot.delete_message(message.from_user.id, int(id_mes_choosing_day))
    data = {'date': datetime_info, 'id_mes': id_user_mes, 'service': service}
    time_oclock_exist = await select_day_without_time_and_users(datetime_info)
    all_places, books = await select_day_time_and_users(datetime_info)
    # buttons_list = await buts_list()
    # logger.debug(f'time_oclock_exist {time_oclock_exist}')
    # logger.debug(f'b_l {buttons_list} booka {books}')
    for admin in await admins_id():
        logger.debug(f'admin {admin}')
        if message.from_user.id == admin:
            # buts = []
            builder = InlineKeyboardBuilder()
            # logger.debug(f'b_l {buttons_list} booka {books}')
            for time, book in zip(all_places, books):
                # logger.debug(f'buts_list {time}\nbooks {book}')
                if time in time_oclock_exist:
                    builder.button(text=f'⚠️ 🕓{time} {book.fullname}', callback_data=f'admtime;{time}')
                else:
                    builder.button(text=f'🕓{time}', callback_data=f'admtime;{time}')
            # builder.button(text='Отменить', callback_data='cancel')
            builder.adjust(2)
            builder.row(types.InlineKeyboardButton(text='Отменить', callback_data='cancel'))
            # key = types.InlineKeyboardMarkup(inline_keyboard=builder)
            await bot.send_message(admin, f'Выберите актуальное время <b>{datetime_info.strftime("%d %B")}</b>',
                                   reply_markup=builder.as_markup())
            # await state.clear()
            await state.set_state(Admin_record_manual.admtime)
            await state.update_data(admtime=data)


@admin_record_user.callback_query(F.data.startswith('2a_man')) #Для записи через reply message
async def rec_manual_existing_day(message: types.CallbackQuery, state: FSMContext):
    date = message.data.split(';')[1] #date_obj.strftime('%Y-%m-%d')
    # datetime_info = datetime.strptime(date, '%Y-%m-%d')
    get_data = await state.get_data()
    id_mes_choosing_day, id_user_mes, service = get_data['admin_broadcast'].get('message_id'), get_data['admin_broadcast'].get('user_id'), get_data['admin_broadcast'].get('service')
    await bot.delete_message(message.from_user.id, int(id_mes_choosing_day))
    # await bot.delete_message(message.from_user.id, int(id_user_mes))  # удаление сообщения от пользователя
    # data = {'day': day, 'table_name': table_name, 'windows_quantity': int(message.text), 'id_mes': id_user_mes}
    data = {'date': date, 'id_mes': id_user_mes, 'service': service}
    datetime_info = datetime.strptime(date, '%Y-%m-%d')
    # data = json.dumps(data)
    # await state.update_data(day=data)
    # time_oclock_exist, books = await select_day_without_time_and_users(datetime_info)
    time_oclock_exist = await select_day_without_time_and_users(datetime_info)
    buttons_list = await buts_list()
    logger.debug(f'time_oclock_exist {time_oclock_exist}')
    logger.debug(f'b_l {buttons_list}')
    for admin in await admins_id():
        if message.from_user.id == admin:
            builder = InlineKeyboardBuilder()
            for time in buttons_list:
                time_norm = datetime.strptime(time, '%H:%M').strftime('%H:%M')
                if time_norm in time_oclock_exist:
                    builder.button(text=f'🕓{time} ⚠️ (занят)', callback_data=f'admtime;{time}')
                else:
                    builder.button(text=f'🕓{time}', callback_data=f'admtime;{time}')
            # builder.button(text='Отменить', callback_data='cancel')
            builder.adjust(2)
            builder.row(types.InlineKeyboardButton(text='Отменить', callback_data='cancel'))
            # key = types.InlineKeyboardMarkup(inline_keyboard=builder)
            await bot.send_message(admin, f'Выберите актуальное время <b>{date}</b>',
                                   reply_markup=builder.as_markup())
            # await state.clear()
            await state.set_state(Admin_record_manual.admtime)
            await state.update_data(admtime=data)

@admin_record_user.callback_query(F.data.startswith('admtime'))
async def adm_time(message: types.CallbackQuery, state: FSMContext):
    get_data = await state.get_data()
    data = get_data.get('admtime')
    date, user_id, service = data.get('date'), data.get('id_mes'), data.get('service')
    date = datetime.strptime(date, '%Y-%m-%d')
    time_clock = message.data.split(';')[1]
    time_obj = datetime.strptime(time_clock, '%H:%M').time()
    date_combine = datetime.combine(date, time_obj)
    user_prop = await select_user(user_id)
    builder = InlineKeyboardBuilder()
    builder.button(text='✅ Подтвердить', callback_data=f'endconfirm')
    builder.button(text='❌ Отменить', callback_data='cancel')
    await message.message.answer(f'Записать пользователя @{user_prop.username} {user_prop.name} на '
                                 f'{date_combine.strftime("%d %B %Y в %H:%M")} на {service}?', reply_markup=builder.as_markup())
    # logger.debug(f'date_combine {date_combine}')
    # date_combine_str = datetime.strftime(date_combine, '')
    await state.set_state(Admin_record_manual.confirm_record)
    logger.info(f'Администратор {message.from_user.username} записывает пользователя {user_id} {user_prop.username} {user_prop.name} на {service} в {date_combine.strftime("%d %B %Y в %H:%M")}')
    await state.update_data(confirm_record={'user_id': user_id, 'date': date_combine.strftime("%Y-%m-%d %H:%M:%S"), 'service': service})

@admin_record_user.callback_query(F.data == 'endconfirm')
async def end_confirm(message: types.CallbackQuery, state: FSMContext):
    get_data = await state.get_data()
    # buttons = [[types.InlineKeyboardButton(text='📅 Добавить в календарь', callback_data='cal')]]
    builder = InlineKeyboardBuilder()
    builder.button(text='📅 Добавить в календарь', callback_data='manual_cal')
    data = get_data['confirm_record']
    user_id, date, service = int(data.get('user_id')), data.get('date'), data.get('service')
    date = datetime.strptime(date, '%Y-%m-%d %H:%M:%S')
    user = await select_user(user_id)
    info = await data_base_book_user_by_admin(date, service, user.username, user.name, user_id)
    if info and not info.get('error'):
        date, service_type, add_event_name, add_event_username, event_uid_var, todo_uid_var, \
        second_alarm_uid, daily_reminder_alarm_uid = info.get('date'), \
        info.get('service_type'), info.get('add_event_name'), info.get('add_event_username'), info.get('event_uid_var'), \
        info.get('todo_uid_var'), info.get('second_alarm_uid'), info.get('daily_reminder_alarm_uid')
        try:
            event_ico, todo_ico = await add_event(user_id=user_id,
                                              date=date,
                                              service=service_type,
                                              name=add_event_name,
                                              username_user=add_event_username,
                                              uid_event=event_uid_var,
                                              uid_alarm_todo=todo_uid_var,
                                              uid_todo=todo_uid_var,
                                              # uid_second_alarm=second_alarm_uid,
                                              daily_reminder_alarm_uid=daily_reminder_alarm_uid)
        except Exception as e:
            logger.error(f'Ошибка при создании календаря {e}')
        stickers = ['CAACAgQAAxkBAAEKg2JlKDPkFGk4XcPrn7tA4W3014EcAQACfQADzjkIDSgZQLclD7jiMAQ',
                    'CAACAgQAAxkBAAEKg2RlKDQdUbju_maPBw6yIoB3TSeX1gACRgADzjkIDe9b4VwEnUr4MAQ',
                    'CAACAgQAAxkBAAEKhrplKt0owgryJsECn-8f0HeOJNIqPgACsgADzjkIDfFwEFWqXzndMAQ',
                    'CAACAgQAAxkBAAEKhrxlKt08M6nHCnHYvB_KE2i-OQFbeQACNwADzjkIDYkSRQa-lhE4MAQ',
                    'CAACAgQAAxkBAAEKhr5lKt3GdUI0ciEVKsza5JusVf9UAANYAAPOOQgNGExgGzL1CNMwBA']
        quantity_stickers = len(stickers)
        sticker = random.randint(0, quantity_stickers-1)
        # date_prop = datetime.strptime(date, '%Y-%m-%d %H:%M:%S')
        # await bot.delete_message(chat_id=message.from_user.id, message_id=wait_message.message_id)

        # try:
        date_rdy = date.strftime("%d %B в %A в %H:%M")
        day, month_usr, week = date.strftime("%d"), await translate_month(
            date.strftime("%B")), await weekday_translate(
            date.strftime('%A'))
        await bot.send_message(
            int(user_id),
            f'Ура!🎉 \n\nТы была записана на \n\n<b>🗓️{day} {month_usr} {week}\n{service}</b>\n'
            f'Мастер @{message.from_user.username}\n\nДо встречи!', message_effect_id='5159385139981059251',
            reply_markup=builder.as_markup())
        # await bot.set_message_reaction(int(user_id), mes_props.message_id, [{"emoji": '❤️'}])
        stickers_prop = await select_option(2)
        if stickers_prop.status is True:
            await bot.send_sticker(user_id, stickers[sticker])
        user = await select_user(user_id)
        for admin in await admins_id():
            await bot.send_message(admin, f'@{user.username} {user.name} {user.phone} был успешно записан на {day} {month_usr} {week}'
                                          f' на {service}')
        await send_telegram(f'Администратор {message.from_user.id} {message.from_user.full_name} записал пользователя {user_id} на {date.strftime(f'%d %B в %A в %H:%M')} на {service_type}')
        await state.set_state(UserStates.manual_add_calendar_device)
        print(f'event_ico {event_ico} \ntodo_ico {todo_ico}')
        await state.update_data(manual_add_calendar_device=f'{event_ico};{todo_ico}')
    else:
        await message.message.answer('К сожалению, это время уже занято. Выберите другое.')
        await state.clear()

@admin_record_user.callback_query(F.data == 'manual_cal', UserStates.manual_add_calendar_device)
async def change_opt_choose(message: types.CallbackQuery, state: FSMContext):
    print('event_ico1111111111')
    get_data = await state.get_data()
    event_and_todo_ico = get_data['add_calendar_device']
    event_ico, todo_ico = event_and_todo_ico.split(';')[0], event_and_todo_ico.split(';')[1]
    # flag = False
    # for admin in config.admins_id:
    #     if message.from_user.id == admin:
    #         flag = True
    # if flag is False:
    #     event_ico = event_ico.replace("admin_", "", 1)  # Заменяет только первый вхождение
    print('event_ico', event_ico)
    logger.debug(f'event_ico {event_ico}')
    path = await get_path_to_ics_files()
    event_ico = FSInputFile(Path(path, event_ico))
    todo_ico = FSInputFile(Path(path, todo_ico))
    await message.message.answer_document(event_ico, caption='Событие в календарь')
    await message.message.answer_document(todo_ico, caption='Задача для списка TODO')